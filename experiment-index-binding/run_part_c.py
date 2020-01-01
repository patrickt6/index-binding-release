"""PART C. The dissociation: is the index variable engaged by the binding task?

    python run_part_c.py \
        --manifest path/to/manifest.jsonl \
        --delta out\\partB\\<name>\\delta.pt --outdir out\\partC\\<name> --layers 14,16,18

THE QUESTION. The banked result is that Qwen2-VL-7B is at chance on cross-image
attribute binding on the cross-image design: find the marked shape in the FRAMED
picture, note its colour, name the shape of that colour in the OTHER picture. That
null has no positive control and no mechanistic account. Part C asks whether the
failure coexists with an INTACT index variable, using the direction fitted in Part B
on a completely different stimulus set.

FOUR ARMS, on the same items and the same two 448 pixel images, so the image token
count per image is 256 in both parts and the direction is transferable by
construction rather than by hope.

* ``binding_clean``  the attribute-binding question, K labelled options, no patch. Expected to
  reproduce the banked chance-level result.
* ``index_probe_clean``  "which picture has the thick frame", two labelled options,
  no patch. This is the index readout ON THE BINDING STIMULI. It is the measurement
  the project has never had: it says whether the model knows which picture is which
  when the pictures are complex.
* ``index_probe_patched``  the Part B direction swapped on the index probe. Says
  whether the direction TRANSFERS to these stimuli at all.
* ``binding_patched``  the same swap on the binding question. The pre-registered
  readout is the rate at which the model's answer becomes
  ``provenance.other_slot_answer``, which is the answer it would give if it read the
  colour from the framed picture and then searched THE WRONG picture, or equivalently
  if the index it uses to decide which picture is which has been exchanged. That is
  the specific behavioural signature of an engaged index, and it is not the same as
  "the answer changed".

Controls on both patched arms: matched random direction, and the same-slot sham.
Content patch on the index probe as the upper bound.

Every outcome has a pre-registered reading. Do not read this file's numbers without
first reading the pre-specified Part C reading rules.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind import hooks as hooks_mod, stimuli
from idxbind.artifacts import write_artifact
from idxbind.prompts import build_prompt_text
from idxbind.scoring import Runner


def refuse_overwrite(target, force: bool) -> None:
    """Refuse to overwrite an existing artifact.

    Some runners write their output file with no uniqueness suffix and silently
    overwrite it, which can destroy an earlier result. Here the
    small preview run and the full run must use different output directories, and if
    they do not, this refuses rather than destroying the earlier one.
    """
    from pathlib import Path as _Path

    target = _Path(target)
    if target.exists() and not force:
        raise SystemExit(
            f"{target} already exists. Use a different --outdir, or pass --force if "
            "you really mean to destroy it. The small preview run and the full run "
            "must not share an output directory."
        )


FRAME_PROBE = (
    "Here are two pictures. Exactly one of them has a thick frame around its edge. "
    "Which picture has the frame? Each option below is listed with a letter beside "
    "it. Answer with that letter alone.\nOptions: A. the first picture, "
    "B. the second picture"
)
FRAME_LABELS = ("A", "B")

FRAME_BORDER_PX = 6
FRAME_MIN_SEPARATION = 2.0


def framed_slot(images: Sequence[Any]) -> Tuple[int, List[float]]:
    """Which PRESENTED picture carries the thick frame, read off the pixels.

    THIS IS NOT TAKEN FROM THE MANIFEST, AND THAT IS DELIBERATE. The manifest's
    ``anchor_slot`` field is NOT the framed slot: checked against the rendered images
    of `r2-k6-S-easy`, it is the complement of the framed slot on 120 of 120 items,
    with zero ambiguous cases, and it disagrees with the banked pipeline's own
    per-cell ``anchor_slot`` on all 120 as well. Deriving the frame probe's gold label
    from that field inverts the gold on every single item, so a model answering the
    probe perfectly would have been scored at 0.0 and reported as not knowing which
    picture is which. That is the third row of the pre-specified Part C table, which is
    the most damaging reading available, reached from a field-naming mismatch.

    The frame is a solid border painted over a flat background, so the pixels settle
    it without ambiguity: compare each image's border band against the median of its
    own interior. The separation is asserted per item rather than assumed, and an item
    whose two images are not clearly separated is dropped rather than guessed at.
    """
    import numpy as np

    scores: List[float] = []
    for image in images:
        array = np.asarray(image.convert("RGB")).astype(float)
        interior = array[FRAME_BORDER_PX:-FRAME_BORDER_PX, FRAME_BORDER_PX:-FRAME_BORDER_PX]
        background = np.median(interior.reshape(-1, 3), axis=0)
        border = np.concatenate([
            array[:FRAME_BORDER_PX].reshape(-1, 3),
            array[-FRAME_BORDER_PX:].reshape(-1, 3),
            array[:, :FRAME_BORDER_PX].reshape(-1, 3),
            array[:, -FRAME_BORDER_PX:].reshape(-1, 3),
        ])
        scores.append(float(np.abs(border - background).mean()))
    best = max(range(len(scores)), key=lambda i: scores[i])
    rest = [value for index, value in enumerate(scores) if index != best]
    if scores[best] - max(rest) < FRAME_MIN_SEPARATION:
        raise ValueError(
            f"no picture is clearly framed: border scores {scores}. The frame probe "
            "has no gold label for this item and it must be dropped, not guessed."
        )
    return best, scores


def load_manifest(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def build_binding_prompt(row: Dict[str, Any]) -> Tuple[str, Tuple[str, ...], str, Optional[str]]:
    """The attribute-binding question with its labelled option block, rebuilt independently.

    Returns ``(prompt text, labels, gold label, other-slot label)``.

    THE OPTION ORDER IS THE MANIFEST'S OWN AND IT IS NOT THE BANKED RUN'S. An earlier
    version of this docstring claimed the label a given word carries is the same one
    the banked run gave it. That is false: the banked pipeline permutes the option
    words per item and records the permutation in its own cells as
    ``options_as_shown``, which the manifest does not carry, and the two orders differ
    on 120 of 120 items of `r2-k6-S-easy`. The chat template scaffolding IS byte
    identical, so the two harnesses ask the same question with a different option
    order, and Part C's per item numbers are therefore not comparable cell for cell
    with banked numbers. The comparison Part C is entitled to make is the qualitative
    one, that binding sits at chance. The provenance block in the artifact says so.

    The final prompt is routed through the single shared prompt builder rather than
    reassembled inline, so any future correction to the chat template only has to be
    made in one place and cannot silently drift between two copies; this is also what
    keeps the prompt byte identical to the banked pipeline's prompt for the same
    manifest row, which is the whole basis on which the chat scaffolding is
    comparable at all.
    """
    options = list(row["options"])
    labels = tuple(row["provenance"]["option_labels"][: len(options)])
    block = "Options: " + ", ".join(
        f"{label}. {word}" for label, word in zip(labels, options)
    )
    question = row["question"].rstrip() + "\n" + block
    gold = labels[options.index(row["answer"])]
    other_word = row["provenance"].get("other_slot_answer")
    other = labels[options.index(other_word)] if other_word in options else None
    prompt = build_prompt_text(question, n_images=2)
    return prompt, labels, gold, other


def build_probe_prompt() -> str:
    return build_prompt_text(FRAME_PROBE, n_images=2)


def build_runner(args: argparse.Namespace) -> Dict[str, Any]:
    tokens = stimuli.tokens_per_image(args.canvas)
    if args.stub:
        from tests.stub_model import build_stub

        stub = build_stub(tokens_per_image=min(tokens, 16), seed=args.seed)
        return {
            "runner": Runner(
                model=stub.model,
                processor=stub.processor,
                canvas=args.canvas,
                tokens_per_image=min(tokens, 16),
                image_pad_id=stub.image_pad_id,
            ),
            "stamp": {
                "model_id": "STUB-random-init",
                "is_anchor_model": False,
                "dtype": "float32",
                "device": "cpu",
                "scope_note": "STUB RUN. Shape check only. No number here is evidence.",
            },
        }
    from idxbind import model as model_mod

    preflight = model_mod.preflight()
    loaded = model_mod.load(args.model)
    stamp = dict(loaded.stamp())
    stamp["preflight"] = preflight
    return {
        "runner": Runner(
            model=loaded.model,
            processor=loaded.processor,
            canvas=args.canvas,
            tokens_per_image=tokens,
            image_pad_id=model_mod.image_pad_id(loaded.processor),
        ),
        "stamp": stamp,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run Part C end to end and write the artifact.

    Notes on choices that are not obvious from the code alone. The random-direction
    control derives its per-item seed with ``sha256`` rather than the built-in
    ``hash``, because Python salts string hashing with ``PYTHONHASHSEED`` so the
    built-in hash makes the draw irreproducible across processes even though the
    artifact records a seed and thereby claims reproducibility that it would not
    actually have. In the patched-cell records, ``binding_patched_is_other`` is
    ``None`` rather than ``False`` when the manifest's other-slot word is not among
    the options for that item, because a stored ``False`` would leave the item in the
    ``rate()`` denominator and dilute the readout downward. Two order-reversed-donor
    passes run per item: one overwrites the index-probe spans as a content upper
    bound on the probe, and a second overwrites the binding-question spans as the
    content upper bound on the binding arm. The binding-arm version is pre-registered
    and not optional, because without it a genuine dissociation and "the task never
    engaged the model at all" predict the same table in every other row of this
    artifact; prior runs already documented a state where a picture-blind constant
    answer beat the model, so if overwriting both image spans with the reversed run's
    activations cannot move the binding answer either, nothing was reading the
    pictures and the index null on the binding arm carries no information about
    indexing.
    """
    ap = argparse.ArgumentParser(description="Part C: the dissociation test")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--delta", required=True, help="delta.pt written by Part B")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="14,16,18")
    ap.add_argument("--alphas", default="1.0,2.0")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force", action="store_true", help="overwrite an existing artifact")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)
    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    import torch
    from PIL import Image

    manifest_path = Path(args.manifest)
    rows_in = load_manifest(manifest_path)
    if args.limit:
        rows_in = rows_in[: args.limit]
    layers = [int(x) for x in args.layers.split(",") if x]
    alphas = [float(x) for x in args.alphas.split(",") if x]

    bundle = torch.load(args.delta, map_location="cpu")
    delta = {int(k): v for k, v in bundle["delta"].items()}
    missing = [layer for layer in layers if layer not in delta]
    if missing:
        raise SystemExit(
            f"the transferred delta has no layers {missing}; it was fitted at "
            f"{sorted(delta)}"
        )

    built = build_runner(args)
    runner: Runner = built["runner"]
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "part_c.json", args.force)
    started = time.time()

    probe_prompt = build_probe_prompt()
    records: List[Dict[str, Any]] = []
    dropped_items: List[Dict[str, Any]] = []
    manifest_anchor_disagreements = 0
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        for row_in in rows_in:
            base_dir = manifest_path.parent
            images = [
                Image.open(base_dir / row_in["img0_path"]).convert("RGB"),
                Image.open(base_dir / row_in["img1_path"]).convert("RGB"),
            ]
            manifest_anchor_slot = int(row_in["anchor_slot"])
            try:
                anchor_slot, frame_scores = framed_slot(images)
            except ValueError as error:
                dropped_items.append({"item_id": row_in["item_id"], "reason": str(error)})
                continue
            if anchor_slot != manifest_anchor_slot:
                manifest_anchor_disagreements += 1
            binding_prompt, labels, gold, other = build_binding_prompt(row_in)

            _, spans = runner.encode(binding_prompt, images)
            _, probe_spans = runner.encode(probe_prompt, images)

            binding_clean = runner.score(binding_prompt, images, labels)
            probe_clean = runner.score(probe_prompt, images, FRAME_LABELS)
            probe_gold = FRAME_LABELS[anchor_slot]

            common = {
                "item_id": row_in["item_id"],
                "anchor_slot": anchor_slot,
                "manifest_anchor_slot": manifest_anchor_slot,
                "frame_border_scores": frame_scores,
                "gold_label": gold,
                "other_slot_label": other,
                "probe_gold_label": probe_gold,
                "binding_clean_label": binding_clean.chosen,
                "binding_clean_correct": binding_clean.chosen == gold,
                "binding_clean_is_other": (
                    (binding_clean.chosen == other) if other is not None else None
                ),
                "binding_clean_margin": binding_clean.margin,
                "binding_clean_tie": binding_clean.is_tie,
                "probe_clean_label": probe_clean.chosen,
                "probe_clean_correct": probe_clean.chosen == probe_gold,
                "probe_clean_margin": probe_clean.margin,
                "k": len(labels),
            }
            records.append({**common, "arm": "clean", "layer": None, "alpha": None})
            handle.write(json.dumps(records[-1], sort_keys=True) + "\n")

            for layer in layers:
                for alpha in alphas:
                    for condition in ("index", "random", "sham"):
                        if condition == "index":
                            vector, signs, seed = (
                                delta[layer], hooks_mod.swap_signs(2, 0, 1), None
                            )
                        elif condition == "random":
                            seed = int(
                                hashlib.sha256(
                                    f"{args.seed}|{row_in['item_id']}|{layer}|{alpha}".encode("utf-8")
                                ).hexdigest()[:8],
                                16,
                            )
                            vector = hooks_mod.matched_random_direction(delta[layer], seed)
                            signs = hooks_mod.swap_signs(2, 0, 1)
                        else:
                            vector, signs, seed = (
                                delta[layer], hooks_mod.sham_signs(2, 0, 1), None
                            )
                        with hooks_mod.patch_directional(
                            runner.model, layer, probe_spans, vector, alpha, signs
                        ):
                            probe_patched = runner.score(
                                probe_prompt, images, FRAME_LABELS
                            )
                        with hooks_mod.patch_directional(
                            runner.model, layer, spans, vector, alpha, signs
                        ):
                            binding_patched = runner.score(binding_prompt, images, labels)
                        record = {
                            **common,
                            "arm": condition,
                            "layer": layer,
                            "alpha": alpha,
                            "random_seed": seed,
                            "probe_patched_label": probe_patched.chosen,
                            "probe_flipped": (
                                probe_clean.chosen == probe_gold
                                and probe_patched.chosen != probe_gold
                            ),
                            "binding_patched_label": binding_patched.chosen,
                            "binding_patched_is_other": (
                                (binding_patched.chosen == other)
                                if other is not None else None
                            ),
                            "binding_patched_changed": (
                                binding_patched.chosen != binding_clean.chosen
                            ),
                            "binding_patched_correct": binding_patched.chosen == gold,
                        }
                        records.append(record)
                        handle.write(json.dumps(record, sort_keys=True) + "\n")

            reversed_prompt = probe_prompt
            reversed_images = [images[1], images[0]]
            donor_inputs, donor_spans = runner.encode(reversed_prompt, reversed_images)
            with hooks_mod.capture_span_states(runner.model, layers, donor_spans) as store:
                runner.forward(donor_inputs)
            for layer in layers:
                with hooks_mod.patch_overwrite(
                    runner.model, layer, probe_spans, store[layer]
                ):
                    probe_content = runner.score(probe_prompt, images, FRAME_LABELS)
                record = {
                    **common,
                    "arm": "content",
                    "layer": layer,
                    "alpha": None,
                    "probe_patched_label": probe_content.chosen,
                    "probe_flipped": (
                        probe_clean.chosen == probe_gold
                        and probe_content.chosen != probe_gold
                    ),
                }
                records.append(record)
                handle.write(json.dumps(record, sort_keys=True) + "\n")

            binding_donor_inputs, binding_donor_spans = runner.encode(
                binding_prompt, reversed_images
            )
            with hooks_mod.capture_span_states(
                runner.model, layers, binding_donor_spans
            ) as binding_store:
                runner.forward(binding_donor_inputs)
            for layer in layers:
                with hooks_mod.patch_overwrite(
                    runner.model, layer, spans, binding_store[layer]
                ):
                    binding_content = runner.score(binding_prompt, images, labels)
                record = {
                    **common,
                    "arm": "binding_content",
                    "layer": layer,
                    "alpha": None,
                    "binding_patched_label": binding_content.chosen,
                    "binding_patched_changed": (
                        binding_content.chosen != binding_clean.chosen
                    ),
                    "binding_patched_correct": binding_content.chosen == gold,
                    "binding_patched_is_other": (
                        (binding_content.chosen == other) if other is not None else None
                    ),
                }
                records.append(record)
                handle.write(json.dumps(record, sort_keys=True) + "\n")
    finally:
        handle.close()

    payload = summarise(
        records, built["stamp"], bundle, args, str(manifest_path),
        dropped_items, manifest_anchor_disagreements,
    )
    payload["wall_clock_seconds"] = time.time() - started
    write_artifact(
        outdir / "part_c.json",
        payload,
        config={
            "part": "C",
            "manifest": str(manifest_path),
            "delta": str(args.delta),
            "layers": layers,
            "alphas": alphas,
            "stub": bool(args.stub),
        },
        seeds={"random_control_seed_base": args.seed},
    )
    print(json.dumps(payload["summary"], indent=2, sort_keys=True))
    print(f"\nartifact: {outdir / 'part_c.json'}")
    return 0


def summarise(
    records: Sequence[Dict[str, Any]],
    stamp: Dict[str, Any],
    bundle: Dict[str, Any],
    args: argparse.Namespace,
    manifest: str,
    dropped_items: Sequence[Dict[str, Any]] = (),
    manifest_anchor_disagreements: int = 0,
) -> Dict[str, Any]:
    clean = [r for r in records if r["arm"] == "clean"]

    def rate(subset, key) -> Optional[float]:
        subset = [r for r in subset if r.get(key) is not None]
        return (sum(1 for r in subset if r[key]) / len(subset)) if subset else None

    cells: Dict[str, Any] = {}
    for record in records:
        if record["arm"] == "clean":
            continue
        key = f"{record['arm']}|L{record['layer']}|a{record['alpha']}"
        cells.setdefault(key, []).append(record)

    per_cell = {}
    for key, group in sorted(cells.items()):
        eligible_probe = [r for r in group if r["probe_clean_correct"]]
        per_cell[key] = {
            "n": len(group),
            "probe_flip_n_eligible": len(eligible_probe),
            "probe_flip_rate": rate(eligible_probe, "probe_flipped"),
            "binding_other_rate": rate(group, "binding_patched_is_other"),
            "binding_changed_rate": rate(group, "binding_patched_changed"),
            "binding_correct_rate": rate(group, "binding_patched_correct"),
        }

    k_values = sorted({r["k"] for r in clean})
    content_binding = [r for r in records if r["arm"] == "binding_content"]
    binding_ceiling_rate = rate(content_binding, "binding_patched_changed")
    if binding_ceiling_rate is None:
        ceiling_status = "NOT MEASURED"
    elif binding_ceiling_rate == 0.0:
        ceiling_status = "CONTENT PATCH DID NOT MOVE THE BINDING ANSWER"
    else:
        ceiling_status = "MEASURED"
    return {
        "part": "C",
        "model": stamp,
        "manifest": manifest,
        "delta_provenance": bundle.get("provenance"),
        "n_items": len(clean),
        "n_dropped_no_clear_frame": len(dropped_items),
        "dropped_items": list(dropped_items),
        "frame_gold_provenance": {
            "source": "detected from the rendered border pixels, not the manifest",
            "manifest_anchor_slot_disagreements": manifest_anchor_disagreements,
            "n_items": len(clean),
            "anchor_slot_balance": {
                str(slot): sum(1 for r in clean if r["anchor_slot"] == slot)
                for slot in (0, 1)
            },
            "note": (
                "the manifest's anchor_slot field is the COMPLEMENT of the framed "
                "slot on this stimulus set, so a disagreement count equal to n_items "
                "is the expected and correct state. A count of zero would mean the "
                "detector is reproducing the manifest field rather than the pixels "
                "and must be investigated before any probe number is read. An "
                "imbalanced anchor_slot_balance lets a constant responder score at "
                "the imbalance rate, so it is reported beside the probe accuracy."
            ),
        },
        "option_block_provenance": {
            "source": "the manifest's own options list and option_labels",
            "matches_banked_pipeline_shown_order": False,
            "note": (
                "the banked pipeline PERMUTES the option words per item and records "
                "the permutation in its own cells as options_as_shown; the manifest "
                "does not carry that permutation, so this harness cannot reproduce "
                "it. Part C's option block therefore differs from the banked one on "
                "every item of r2-k6-S-easy, and Part C's per item numbers are NOT "
                "comparable cell for cell with banked numbers. The chat template "
                "scaffolding IS byte identical, and the qualitative banked claim "
                "(binding at chance) remains the comparison being made."
            ),
        },
        "patched_letter_histogram": {
            key: {
                label: sum(
                    1 for r in records
                    if r["arm"] == key.split("|")[0]
                    and str(r["layer"]) == key.split("|")[1][1:]
                    and str(r["alpha"]) == key.split("|")[2][1:]
                    and r.get("binding_patched_label") == label
                )
                for label in sorted(
                    {r.get("binding_patched_label") for r in records
                     if r.get("binding_patched_label") is not None}
                )
            }
            for key in sorted(cells)
        },
        "summary": {
            "binding_clean_accuracy": rate(clean, "binding_clean_correct"),
            "binding_clean_other_rate": rate(clean, "binding_clean_is_other"),
            "binding_chance": [1.0 / k for k in k_values],
            "index_probe_clean_accuracy": rate(clean, "probe_clean_correct"),
            "index_probe_chance": 0.5,
            "binding_clean_tie_fraction": rate(clean, "binding_clean_tie"),
            "binding_content_ceiling_change_rate": binding_ceiling_rate,
            "binding_content_ceiling_other_rate": rate(
                content_binding, "binding_patched_is_other"
            ),
            "binding_content_ceiling_status": ceiling_status,
            "dissociation_gate": (
                "THE TABLE THAT SEPARATES THE TWO ACCOUNTS IS THE BINDING CONTENT "
                "CEILING, NOT THE PROBE. A frame probe at ceiling with the binding arm "
                "at chance and no rise in the other-slot rate is produced BOTH by the "
                "dissociation and by the task never engaging the model, and those two "
                "predict the same numbers in every other row of this artifact. Only "
                "binding_content_ceiling_status distinguishes them. If it is not "
                "MEASURED, the dissociation is NOT established and the correct reading "
                "is the third row of the pre-registration document section 5. A ceiling frame "
                "probe does not license the dissociation on its own: it is a global "
                "saliency discrimination and it shares no machinery with the index "
                "question beyond the two-option forced choice."
            ),
            "reading": (
                "The dissociation requires index_probe_clean_accuracy at or near "
                "ceiling WHILE binding_clean_accuracy sits at chance. If the index "
                "probe is also at chance, the binding null is not a binding-specific "
                "failure and must not be described as one."
            ),
        },
        "per_cell": per_cell,
        "records": list(records),
        "note": (
            "binding_other_rate is the pre-registered readout for an engaged index: "
            "the rate at which the patched answer becomes the shape that the OTHER "
            "picture would have supplied. It is not the same as binding_changed_rate "
            "and the two must not be substituted for one another."
        ),
    }


if __name__ == "__main__":
    raise SystemExit(main())
