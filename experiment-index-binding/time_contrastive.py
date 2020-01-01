"""Measure the two per-cell costs the battery is made of, so the estimate is not a guess.

Times, on the real card at the real prompt length:
  * a plain scored forward (the base condition and every capture),
  * a scored forward under an answer-position injection hook (every causal condition),
  * a fit pair (two captured forwards),
and then prints the arithmetic for the full battery at the pre-registered sizes.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from idxbind import contrastive as ct, engine, stimuli
from idxbind.scoring import Runner


def timeit(fn, repeats: int) -> float:
    import torch

    fn()
    torch.cuda.synchronize()
    started = time.time()
    for _ in range(repeats):
        fn()
    torch.cuda.synchronize()
    return (time.time() - started) / repeats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", dest="setdir", default="out/sets/distinct-60")
    ap.add_argument("--repeats", type=int, default=8)
    args = ap.parse_args()

    setdir = Path(args.setdir)
    items = stimuli.load_items(setdir)
    split = stimuli.load_split(setdir)
    by_id = {item.item_id: item for item in items}
    fit_items = [by_id[i] for i in split["fit_ids"] if i in by_id]
    test_items = [by_id[i] for i in split["test_ids"] if i in by_id]
    print(f"set has {len(fit_items)} fit items and {len(test_items)} test items")

    from idxbind import model as model_mod

    load_started = time.time()
    loaded = model_mod.load(model_mod.ANCHOR_MODEL_ID)
    load_seconds = time.time() - load_started
    runner = Runner(
        model=loaded.model,
        processor=loaded.processor,
        canvas=stimuli.CANVAS,
        tokens_per_image=loaded.tokens_per_image,
        image_pad_id=model_mod.image_pad_id(loaded.processor),
        n_images=2,
    )
    print(f"model load: {load_seconds:.1f} s")

    item = fit_items[0]
    images = {item.item_id: engine.load_images(setdir, item)}
    pair = ct.arm_a_pairs([item], images)[0]
    direction, _ = ct.fit_direction(runner, [pair], [12])

    plain = timeit(lambda: ct.score_with_injection(runner, pair.pos), args.repeats)
    injected = timeit(
        lambda: ct.score_with_injection(runner, pair.pos, 12, direction[12], 2.0),
        args.repeats,
    )
    captured = timeit(
        lambda: ct.last_state(runner, pair.pos.prompt_text, pair.pos.images, [8, 12, 16, 20]),
        args.repeats,
    )
    print(f"\nplain scored forward      : {plain*1000:8.1f} ms")
    print(f"injected scored forward   : {injected*1000:8.1f} ms")
    print(f"captured forward, 4 layers: {captured*1000:8.1f} ms")

    n_fit, n_test = len(fit_items), len(test_items)
    fits = 8                      # A_id, A_sw, A_shuf, A_noimg, B1, B2, B1_grey, B1_shuf
    fit_forwards = fits * n_fit * 2
    cells = n_test * 2
    inject_names = 7
    layers, alphas, arms = 4, 6, 2         # arms = real and matched random
    causal_forwards = cells * (1 + inject_names * layers * alphas * arms)
    total = fit_forwards * captured + causal_forwards * injected
    print(f"\nfit stage    : {fit_forwards:6d} captured forwards")
    print(f"causal stage : {causal_forwards:6d} injected forwards "
          f"({cells} cells x (1 base + {inject_names}x{layers}x{alphas}x{arms}))")
    print(f"estimated compute: {total/3600:.2f} GPU hours, plus {load_seconds/60:.1f} min to load")
    print(f"one legend only, one layer: "
          f"{(fit_forwards*captured + cells*(1+inject_names*1*alphas*arms)*injected)/3600:.2f} GPU hours")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
