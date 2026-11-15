import argparse
from collections import Counter, defaultdict
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import random
import re
import time


MODEL = "Qwen/Qwen2.5-VL-3B-Instruct"
REVISION = "66285546d2b821cf421d4f5eb2576359d3770cd3"
SEED = 20261108


def parse_answer(text):
    if re.search(r"\b(?:A\s*(?:or|and|/)\s*B|B\s*(?:or|and|/)\s*A)\b", text, re.I):
        return None
    labels = set(re.findall(r"\b(?i:Option|Picture|Image|Answer(?:\s+is)?)\s*:?\s+([AB])\b", text))
    initial = re.match(r"^\s*([AB])(?:[.!:]|\s*$)", text)
    if initial:
        labels.add(initial.group(1))
    labels = {x.upper() for x in labels}
    return next(iter(labels)) if len(labels) == 1 else None


@contextmanager
def steering_hook(layer, direction, alpha, prompt_length):
    def hook(module, inputs, output):
        hidden = output[0] if isinstance(output, tuple) else output
        if hidden.shape[1] != prompt_length:
            return output
        edited = hidden.clone()
        edited[:, -1, :] += alpha * direction.to(hidden)
        return (edited, *output[1:]) if isinstance(output, tuple) else edited

    handle = layer.register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


def language_layers(model):
    if hasattr(model.model, "language_model"):
        return model.model.language_model.layers
    return model.model.layers


def encode_batch(model, processor, records):
    from PIL import Image

    texts, images = [], []
    for record in records:
        pair = [Image.open(p).convert("RGB") for p in record["images"]]
        messages = [{"role": "user", "content": [
            {"type": "image", "image": pair[0]},
            {"type": "image", "image": pair[1]},
            {"type": "text", "text": record["prompt"]},
        ]}]
        texts.append(processor.apply_chat_template(messages, tokenize=False,
                                                  add_generation_prompt=True))
        images.extend(pair)
    inputs = processor(text=texts, images=images, padding=True, return_tensors="pt")
    return inputs.to(model.device)


def score_generated_batch(model, processor, records, layer=None, direction=None,
                          alpha=0., max_new_tokens=32):
    import torch
    from contextlib import nullcontext

    inputs = encode_batch(model, processor, records)
    length = inputs["input_ids"].shape[1]
    context = (steering_hook(language_layers(model)[layer], direction, alpha, length)
               if direction is not None and alpha != 0 else nullcontext())
    with context, torch.inference_mode():
        output = model.generate(**inputs, do_sample=False, use_cache=True,
                                max_new_tokens=max_new_tokens,
                                return_dict_in_generate=True, output_logits=True)
    tokenizer = processor.tokenizer
    ids = [tokenizer.encode(x, add_special_tokens=False) for x in ["A", "B"]]
    if any(len(x) != 1 for x in ids):
        raise ValueError("A/B labels must each be one token")
    first = output.logits[0].float().cpu()
    tokens = output.sequences[:, length:].cpu()
    eos = model.generation_config.eos_token_id
    eos = [eos] if isinstance(eos, int) else eos
    rows = []
    for i, record in enumerate(records):
        response = tokenizer.decode(tokens[i], skip_special_tokens=True).strip()
        complete = any(token in eos for token in tokens[i].tolist())
        a, b = [float(first[i, x[0]]) for x in ids]
        probs = first[i].softmax(-1)
        rows.append({**record, "primary_readout": "generated_answer",
                     "generated_response": response,
                     "generated_answer": parse_answer(response) if complete else None,
                     "generation_complete": complete, "generation_eos_token_ids": eos,
                     "generated_token_ids": tokens[i].tolist(),
                     "actual_first_token": tokenizer.decode([int(tokens[i, 0])]),
                     "a_logit": a, "b_logit": b, "gap": a - b,
                     "legacy_forced_answer": "A" if a > b else "B",
                     "legacy_on_label_mass": sum(float(probs[x[0]]) for x in ids),
                     "layer": layer, "alpha": alpha})
    return rows


def summarize(rows):
    n = len(rows)
    counts = Counter(r["generated_answer"] for r in rows)
    return {"n": n, "parsed": n - counts[None],
            "generated_correct": sum(r["generated_answer"] == r["target"] for r in rows),
            "generated_accuracy": sum(r["generated_answer"] == r["target"] for r in rows) / n,
            "generated_A_share": counts["A"] / n, "generated_B_share": counts["B"] / n,
            "legacy_forced_accuracy": sum(r["legacy_forced_answer"] == r["target"] for r in rows) / n}


def make_records(pairs, images, task="color", both_orders=True):
    records = []
    for pair in pairs:
        for order in ([(0, 1), (1, 0)] if both_orders else [(0, 1)]):
            for scene in [0, 1]:
                suffix = "a" if scene == 0 else "b"
                attribute = pair[f"{task}_{suffix}"]
                records.append({"pair_id": pair["pair_id"], "order": list(order),
                    "task": task, "query_attribute": attribute,
                    "target": "AB"[order.index(scene)],
                    "red_target": "AB"[order.index(0 if pair["color_a"] == "red" else 1)]
                                  if {pair["color_a"], pair["color_b"]} == {"red", "blue"} else None,
                    "images": [str(Path(images) / Path(pair[f"image_{'ab'[s]}"]).name) for s in order],
                    "prompt": f"Which picture has the {attribute} shape? Option A or B."})
    return records


def prepare(dataset, images, outdir, n_fit, n_test):
    original = json.loads((dataset / "balanced_120_manifest.json").read_text())
    excluded = {r["pair_id"] for r in original}
    pairs = {r["pair_id"]: r for r in
             map(json.loads, (dataset / "metadata/all.jsonl").read_text().splitlines())}
    candidates = sorted([r for r in pairs.values() if r["pair_id"] not in excluded
                         and {r["color_a"], r["color_b"]} == {"red", "blue"}],
                        key=lambda r: r["pair_id"])
    random.Random(SEED).shuffle(candidates)
    if len(candidates) < n_fit + n_test:
        raise ValueError("Not enough independent red/blue pairs")
    selected = {"fit": candidates[:n_fit], "test": candidates[n_fit:n_fit+n_test]}
    hashes = {split: {hashlib.sha256((images / Path(p[f"image_{s}"]).name).read_bytes()).hexdigest()
                      for p in group for s in "ab"} for split, group in selected.items()}
    if hashes["fit"] & hashes["test"]:
        raise ValueError("An image is shared across fit and test")
    artifact = {"seed": SEED, "contrast": "red minus blue, equal A/B targets per color",
                "scope": "Queried-color contrast; does not isolate visual color from question text",
                "selection": "Exclude original 60 pairs; fixed random split before model evaluation",
                "image_hashes": {k: sorted(v) for k, v in hashes.items()}, **selected}
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "manifest.json"
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(artifact, indent=2))
    return artifact


def fit_directions(records, states):
    import torch

    counts = Counter((r["query_attribute"], r["target"]) for r in records)
    if len(counts) != 4 or len(set(counts.values())) != 1:
        raise ValueError("Fitting requires exact color-by-answer balance")
    groups = defaultdict(dict)
    for i, r in enumerate(records):
        groups[(r["pair_id"], tuple(r["order"]))][r["query_attribute"]] = i
    if any(set(g) != {"red", "blue"} for g in groups.values()):
        raise ValueError("Fitting needs complete paired red/blue queries")
    result = {"balanced": {}, "letter": {}}
    for layer, values in states.items():
        result["balanced"][layer] = torch.stack([values[g["red"]] - values[g["blue"]]
                                               for g in groups.values()]).mean(0)
        result["letter"][layer] = torch.stack([
            values[next(i for i in g.values() if records[i]["target"] == "A")]
            - values[next(i for i in g.values() if records[i]["target"] == "B")]
            for g in groups.values()]).mean(0)
    return result


def capture_states(model, processor, records, layers, batch_size):
    import torch

    saved = {layer: [] for layer in layers}
    for start in range(0, len(records), batch_size):
        inputs = encode_batch(model, processor, records[start:start+batch_size])
        handles = []
        for layer in layers:
            def hook(module, args, output, index=layer):
                value = output[0] if isinstance(output, tuple) else output
                saved[index].append(value[:, -1].detach().float().cpu())
            handles.append(language_layers(model)[layer].register_forward_hook(hook))
        try:
            with torch.inference_mode():
                model(**inputs, use_cache=False)
        finally:
            for handle in handles:
                handle.remove()
    return {layer: torch.cat(values) for layer, values in saved.items()}


def main():
    import torch
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["prepare", "fit", "evaluate", "original"])
    parser.add_argument("--dataset", type=Path, default=Path(__file__).parent / "dataset")
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--fit-dir", type=Path)
    parser.add_argument("--legacy-direction", type=Path)
    parser.add_argument("--fit-pairs", type=int, default=24)
    parser.add_argument("--test-pairs", type=int, default=24)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare(args.dataset, args.images, args.outdir, args.fit_pairs, args.test_pairs)
        return
    args.outdir.mkdir(parents=True, exist_ok=True)
    destination = args.outdir / ("directions.pt" if args.phase == "fit" else "responses.jsonl")
    if destination.exists():
        raise FileExistsError(destination)
    processor = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
    processor.tokenizer.padding_side = "left"
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL, revision=REVISION, torch_dtype=torch.float16, device_map={"": 0}).eval()
    layers = [27, 29, 31]
    started = time.monotonic()
    manifest = json.loads(args.manifest.read_text()) if args.manifest else None
    if args.phase == "fit":
        records = make_records(manifest["fit"], args.images)
        states = capture_states(model, processor, records, layers, args.batch_size)
        directions = fit_directions(records, states)
        torch.save({"directions": directions, "records": records, "states": states,
                    "manifest": manifest, "model": MODEL, "revision": REVISION}, destination)
        print(json.dumps({arm: {l: float(v.norm()) for l, v in bank.items()}
                          for arm, bank in directions.items()}), flush=True)
        return
    if args.phase == "original":
        raw = json.loads((args.dataset / "balanced_120_manifest.json").read_text())
        pairs = list({r["pair_id"]: r for r in raw}.values())
        saved = torch.load(args.legacy_direction, map_location="cpu", weights_only=False)
        directions = {"original": {l: saved["d_color"][l] for l in layers}}
        alphas = [-2., -1., 1., 2.]
        both_orders = False
    else:
        saved = torch.load(args.fit_dir / "directions.pt", map_location="cpu", weights_only=False)
        if saved["manifest"] != manifest:
            raise ValueError("Directions and evaluation manifest differ")
        pairs = manifest["test"]
        directions = {"letter": saved["directions"]["letter"], "balanced_matched": {},
                      "random": {}, "balanced_raw": saved["directions"]["balanced"]}
        for l in layers:
            reference = directions["letter"][l]
            fitted = directions["balanced_raw"][l]
            if fitted.norm() == 0:
                raise ValueError("Balanced direction has zero norm")
            directions["balanced_matched"][l] = fitted / fitted.norm() * reference.norm()
            vector = torch.randn(reference.shape, generator=torch.Generator().manual_seed(SEED+l))
            directions["random"][l] = vector / vector.norm() * reference.norm()
        alphas = [-2., -1., -.5, -.25, .25, .5, 1., 2.]
        both_orders = True
    if args.pilot:
        pairs = manifest["fit"][:1] if args.phase == "evaluate" else pairs[:1]
        layers, alphas = [29], [-.5, .5]
    conditions = []
    for task in ["color", "shape"]:
        records = make_records(pairs, args.images, task, both_orders)
        conditions.append((task, records, "baseline", None, 0.))
        for arm in directions:
            for layer in layers:
                for alpha in alphas:
                    if args.phase != "original" and (task == "shape" or arm == "balanced_raw"):
                        if abs(alpha) != (0.5 if args.pilot else 2.):
                            continue
                    conditions.append((task, records, arm, layer, alpha))
    config = {"phase": args.phase, "model": MODEL, "revision": REVISION,
              "primary_readout": "generated_answer", "max_new_tokens": 32,
              "intervention": "final prompt token during prefill only",
              "seed": SEED, "batch_size": args.batch_size, "pilot": args.pilot,
              "pilot_population": "fit images only" if args.pilot and args.phase == "evaluate" else None,
              "layers": layers, "alphas": alphas,
              "pair_ids": [r["pair_id"] for r in pairs],
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "conditions": len(conditions), "planned_responses": sum(len(c[1]) for c in conditions)}
    (args.outdir / "config.json").write_text(json.dumps(config, indent=2))
    summaries = []
    with destination.open("w") as handle:
        for task, records, arm, layer, alpha in conditions:
            rows = []
            direction = None if layer is None else directions[arm][layer]
            for start in range(0, len(records), args.batch_size):
                batch = score_generated_batch(model, processor, records[start:start+args.batch_size],
                                              layer, direction, alpha)
                for row in batch:
                    row.update(arm=arm, injected_norm=0. if direction is None else float(direction.norm())*abs(alpha))
                    handle.write(json.dumps(row) + "\n")
                handle.flush()
                rows.extend(batch)
            summary = {"task": task, "arm": arm, "layer": layer, "alpha": alpha,
                       **summarize(rows)}
            if rows[0]["red_target"] is not None:
                summary["red_choice_share"] = sum(r["generated_answer"] == r["red_target"] for r in rows) / len(rows)
            summaries.append(summary)
            print(json.dumps(summary), flush=True)
            (args.outdir / "summary.json").write_text(json.dumps(summaries, indent=2))
    (args.outdir / "runtime.json").write_text(json.dumps({"elapsed_s": time.monotonic()-started,
        "peak_memory_bytes": torch.cuda.max_memory_allocated(), "gpu": torch.cuda.get_device_name(0)}))


if __name__ == "__main__":
    main()
