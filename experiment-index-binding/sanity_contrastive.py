"""The tiny sanity run for the answer-position contrastive arms. EYEBALL, not a battery.

Governed by
`the contrastive prompt pre-registration`.

Four things and nothing else:

  S1  print both members of an Arm A pair and an Arm B pair verbatim, and the exact
      character-level difference between them;
  S2  print the token AT the extraction position and its two neighbours, so a human
      can see that the position read is the final prompt token;
  S3  greedily generate a few tokens from a handful of cells, raw, unfiltered;
  S4  fit the direction on a handful of items and print its L2 norm per layer, plus
      the norm of the two control fits for scale.

It writes nothing to the results file; the human copies what it prints. It DOES write
a small artifact so the numbers are recoverable.

    %PY% sanity_contrastive.py --set out/sets/distinct-60 --outdir out/sanity
"""

from __future__ import annotations

import argparse
import difflib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

from idxbind import contrastive as ct, engine, stimuli
from idxbind.artifacts import write_artifact
from idxbind.scoring import Runner


def rule(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def show_pair(pair: ct.ContrastPair) -> Dict[str, Any]:
    print(f"\npair_id: {pair.pair_id}   arm: {pair.arm}")
    print(f"meta: {json.dumps(pair.meta, sort_keys=True)}")
    print("\n--- POS member prompt, verbatim, repr so whitespace is visible ---")
    print(repr(pair.pos.prompt_text))
    print("\n--- NEG member prompt, verbatim ---")
    print(repr(pair.neg.prompt_text))
    identical = pair.pos.prompt_text == pair.neg.prompt_text
    print(f"\nprompt bytes identical: {identical}")
    if not identical:
        print("--- character level diff, POS against NEG ---")
        for line in difflib.unified_diff(
            pair.pos.prompt_text.split(), pair.neg.prompt_text.split(),
            lineterm="", n=1,
        ):
            print("   " + line)
    pos_bytes = [ct._image_bytes(i) for i in pair.pos.images]
    neg_bytes = [ct._image_bytes(i) for i in pair.neg.images]
    print(f"images identical in order: {pos_bytes == neg_bytes}")
    print(f"images are the same two pictures reversed: {pos_bytes == neg_bytes[::-1]}")
    return {
        "pair_id": pair.pair_id,
        "prompt_bytes_identical": identical,
        "images_reversed": pos_bytes == neg_bytes[::-1],
        "pos_prompt": pair.pos.prompt_text,
        "neg_prompt": pair.neg.prompt_text,
        "meta": pair.meta,
    }


def show_position(runner: Runner, cell) -> Dict[str, Any]:
    tokenizer = runner.processor_tokenizer()
    inputs, spans = runner.encode(cell.prompt_text, cell.images)
    ids = inputs["input_ids"][0].tolist()
    n_tokens = len(ids)
    span = ct.answer_span(n_tokens)
    ct.assert_answer_index(n_tokens, span.start)
    tail = [
        (index, int(ids[index]), tokenizer.decode([int(ids[index])]))
        for index in range(max(0, n_tokens - 6), n_tokens)
    ]
    print(f"\nn_tokens = {n_tokens}")
    print(f"image spans = {[s.as_tuple() for s in spans]}")
    print(f"answer_span = {span.as_tuple()}  (start must be n_tokens - 1 = {n_tokens - 1})")
    print("last six token positions, index / id / decoded:")
    for index, token_id, text in tail:
        marker = "   <== EXTRACTION AND READOUT POSITION" if index == span.start else ""
        print(f"   {index:5d}  {token_id:8d}  {text!r}{marker}")
    return {
        "n_tokens": n_tokens,
        "answer_index": span.start,
        "image_spans": [s.as_tuple() for s in spans],
        "tail_tokens": [{"index": i, "id": t, "text": s} for i, t, s in tail],
    }


def generate(runner: Runner, cell, max_new_tokens: int = 10) -> Dict[str, Any]:
    """Greedy decode, raw. No template, no filtering, no cleanup of the output."""
    import torch

    inputs, _spans = runner.encode(cell.prompt_text, cell.images)
    payload = runner.to_device(inputs)
    with torch.no_grad():
        out = runner.model.generate(
            **payload, max_new_tokens=max_new_tokens, do_sample=False
        )
    prompt_len = int(inputs["input_ids"].shape[-1])
    new_ids = out[0][prompt_len:].tolist()
    tokenizer = runner.processor_tokenizer()
    text = tokenizer.decode(new_ids)
    scored = ct.score_with_injection(runner, cell)
    print(
        f"\nitem {cell.spec.item_id}  order {tuple(cell.spec.order)}  "
        f"legend {cell.spec.legend_id}  query {cell.query_desc!r}  gt {cell.gt_label}"
    )
    print(f"   raw generation: {text!r}")
    print(f"   forced choice: chose {scored['chosen']!r} (slot {scored['chosen_slot']}), "
          f"logprobs {[round(v, 4) for v in scored['logprobs']]}, "
          f"on-label mass {scored['on_label_mass']:.4f}")
    print(f"   top {ct.TOPK} at the answer position: "
          + ", ".join(f"{t['token']!r} p={t['p']:.4f}" for t in scored["top_tokens"]))
    return {
        "item_id": cell.spec.item_id,
        "order": list(cell.spec.order),
        "legend_id": cell.spec.legend_id,
        "query_desc": cell.query_desc,
        "gt_label": cell.gt_label,
        "generation": text,
        "generation_ids": new_ids,
        "scored": scored,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="tiny sanity run, both arms")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--n-items", type=int, default=4)
    ap.add_argument("--layers", default="8,12,16,20")
    ap.add_argument("--model", default=None)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--seed", type=int, default=20260819)
    args = ap.parse_args(argv)

    outdir = Path(args.outdir)
    target = outdir / "sanity.json"
    if target.exists():
        raise SystemExit(f"{target} already exists; choose a fresh --outdir")

    layers = [int(x) for x in args.layers.split(",") if x.strip()]
    setdir = Path(args.setdir)
    items = stimuli.load_items(setdir)
    split = stimuli.load_split(setdir)
    by_id = {item.item_id: item for item in items}
    fit_items = [by_id[i] for i in split["fit_ids"] if i in by_id][: args.n_items]
    if len(fit_items) < 2:
        raise SystemExit("need at least two fit items")

    from idxbind import model as model_mod

    preflight = model_mod.preflight()
    print(json.dumps(preflight, indent=2, default=str))
    loaded = model_mod.load(args.model or model_mod.ANCHOR_MODEL_ID, canvas=args.canvas)
    runner = Runner(
        model=loaded.model,
        processor=loaded.processor,
        canvas=args.canvas,
        tokens_per_image=loaded.tokens_per_image,
        image_pad_id=model_mod.image_pad_id(loaded.processor),
        n_images=2,
    )
    print(json.dumps(loaded.stamp(), indent=2, default=str))

    images = {item.item_id: engine.load_images(setdir, item) for item in fit_items}
    arm_a = ct.arm_a_pairs(fit_items, images, legend_id="identity")
    arm_a_sw = ct.arm_a_pairs(fit_items, images, legend_id="swapped")
    arm_b1 = ct.arm_b_pairs(fit_items, images, sub="B1")
    arm_b2 = ct.arm_b_pairs(fit_items, images, sub="B2")

    record: Dict[str, Any] = {"stamp": loaded.stamp(), "preflight": preflight,
                              "fit_ids": [i.item_id for i in fit_items], "layers": layers}

    rule("S1a. ARM A pair 0. Same question, same pictures, target moved between slots.")
    record["S1_arm_a"] = show_pair(arm_a[0])
    rule("S1b. ARM B1 pair 0. Same pictures, one colour word changed.")
    record["S1_arm_b1"] = show_pair(arm_b1[0])
    rule("S1c. ARM B2 pair 0. Off target, both colours absent from both pictures.")
    record["S1_arm_b2"] = show_pair(arm_b2[0])

    rule("S2. The extraction position. Arm A POS member of pair 0.")
    record["S2_arm_a"] = show_position(runner, arm_a[0].pos)
    rule("S2b. The extraction position. Arm B1 POS member of pair 0.")
    record["S2_arm_b1"] = show_position(runner, arm_b1[0].pos)

    rule("S3. Raw greedy generations. Unfiltered.")
    generations: List[Dict[str, Any]] = []
    for pair in arm_a[:2]:
        generations.append(generate(runner, pair.pos))
        generations.append(generate(runner, pair.neg))
    for pair in arm_b1[:1]:
        generations.append(generate(runner, pair.pos))
        generations.append(generate(runner, pair.neg))
    for pair in arm_b2[:1]:
        generations.append(generate(runner, pair.pos))
    record["S3_generations"] = generations
    correct = [
        g for g in generations
        if g["gt_label"] is not None and g["scored"]["chosen"] == g["gt_label"]
    ]
    gradeable = [g for g in generations if g["gt_label"] is not None]
    print(f"\nforced-choice correct on the gradeable Arm A cells: "
          f"{len(correct)}/{len(gradeable)}")
    record["S3_arm_a_correct"] = [len(correct), len(gradeable)]

    rule("S4. Fitted directions and their norms.")
    fits: Dict[str, Any] = {}
    for name, pairs in (
        ("A_identity", arm_a),
        ("A_swapped", arm_a_sw),
        ("B1", arm_b1),
        ("B2_offtarget", arm_b2),
        ("A_identity_noimg", [ct.with_images(p, ct.noise_like(args.seed)) for p in arm_a]),
        ("A_identity_shuffled", ct.shuffle_pairs(arm_a, args.seed)),
    ):
        vectors, count = ct.fit_direction(runner, pairs, layers)
        fits[name] = vectors
        norms = {str(layer): ct.l2(vectors[layer]) for layer in layers}
        print(f"{name:22s} n_pairs={count}  " +
              "  ".join(f"L{layer}={norms[str(layer)]:9.4f}" for layer in layers))
        record.setdefault("S4_norms", {})[name] = norms
        record.setdefault("S4_n_pairs", {})[name] = count

    print("\ncosines, for orientation only. The reading rule is not applied here.")
    cos_record: Dict[str, Dict[str, Any]] = {}
    for label, left, right in (
        ("C1 legend  A_identity vs A_swapped", "A_identity", "A_swapped"),
        ("C2 no-image A_identity vs noimg", "A_identity", "A_identity_noimg"),
        ("C5 shuffle A_identity vs shuffled", "A_identity", "A_identity_shuffled"),
        ("armA vs armB1", "A_identity", "B1"),
        ("armB1 vs armB2 offtarget", "B1", "B2_offtarget"),
    ):
        row: Dict[str, Any] = {}
        rendered = []
        for layer in layers:
            try:
                value = ct.cosine(fits[left][layer], fits[right][layer])
                row[str(layer)] = value
                rendered.append(f"L{layer}={value:+.4f}")
            except ValueError as error:
                row[str(layer)] = None
                rendered.append(f"L{layer}=undef")
        print(f"{label:38s} " + "  ".join(rendered))
        cos_record[label] = row
    record["S4_cosines"] = cos_record

    ratios: Dict[str, Dict[str, float]] = {}
    for name in ("A_identity_noimg", "A_identity_shuffled"):
        ratios[name] = {
            str(layer): record["S4_norms"][name][str(layer)]
            / record["S4_norms"]["A_identity"][str(layer)]
            for layer in layers
        }
    print("\nnorm ratio against A_identity:")
    for name, row in ratios.items():
        print(f"{name:22s} " + "  ".join(f"L{layer}={row[str(layer)]:.4f}" for layer in layers))
    record["S4_norm_ratios"] = ratios

    written = write_artifact(target, record, config=vars(args), seeds={"seed": args.seed})
    print(f"\nwrote {written}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
