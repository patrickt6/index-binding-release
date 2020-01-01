"""Stimuli: N images, one object each, rendered on CPU and deterministic by seed.

Four MODES, because the experiment needs four different content relationships
between the slots and forking the generator would have let them drift apart.

* ``distinct``   the Part A and Part B set. Two images, objects differing in BOTH
  colour and shape, so "which picture contains the red circle" is answerable from
  either attribute alone. This is a positive control for the harness, not a binding
  test.
* ``identical_nuisance``  two images with the SAME colour and the SAME shape,
  differing only in the object's centre and radius. Slot occupancy is the only thing
  that distinguishes the options once the query names the shared object.
* ``identical_byte``  two images that are byte identical. The strongest form of the
  identical-content condition: there is no visual difference at all between the
  slots, so a direction that still swaps the answer cannot be entangled with content.
  Byte identity is verified after rendering, not assumed.
* ``three_distinct``  three images, all differing in colour and shape, for the
  non-ordinal transport condition.

Design decisions that apply to every mode.

* CANVAS IS 448 BY 448, not 224. Under Qwen2-VL a 28 pixel side maps to one image
  token after the 2x2 patch merge, so 448 gives 16 by 16 = 256 image tokens per image
  and 224 gives 64. 448 is chosen because the attribute-binding stimulus set that
  Part C reuses is also rendered at 448, and the index direction estimated in Part B
  is only transferable to Part C if the image token count per image is IDENTICAL in
  both. Pinning both at 256 tokens removes a transfer confound that would otherwise
  make a Part C null uninterpretable.
* POSITION AND RADIUS ARE RESAMPLED PER SCENE, independently for each image, so slot
  identity is decorrelated from where the object sits. Without this, "the object
  nearer the top" could stand in for "the first picture". The one exception is
  ``identical_byte``, where by construction the scenes are the same, and there the
  decorrelation is supplied by the order reversal alone.
* THE SAME RENDERED FILES ARE SHOWN IN BOTH ORDERS. The mirrored presentation is an
  exact content control: byte identical pixels, only the slot changes. Nothing is
  re-rendered for the reversed order.

Nothing here imports torch.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw

__all__ = [
    "CANVAS",
    "BACKGROUND",
    "COLOURS",
    "SHAPES",
    "MODES",
    "tokens_per_image",
    "Scene",
    "Item",
    "draw_scene",
    "build_items",
    "check_set",
    "write_set",
    "load_items",
    "load_split",
]

CANVAS: int = 448
BACKGROUND: Tuple[int, int, int] = (160, 160, 160)

COLOURS: Dict[str, Tuple[int, int, int]] = {
    "red": (220, 40, 40),
    "blue": (40, 70, 220),
    "green": (40, 160, 60),
    "yellow": (230, 200, 40),
    "orange": (235, 130, 30),
    "purple": (140, 60, 190),
}
SHAPES: Tuple[str, ...] = ("circle", "triangle", "square", "diamond", "hexagon", "star")

MODES: Tuple[str, ...] = (
    "distinct",
    "identical_nuisance",
    "identical_byte",
    "three_distinct",
)

RADIUS_MIN: int = 52
RADIUS_MAX: int = 84
MARGIN: int = 14

GENERATOR_VERSION = "idxbind-stimuli-1.1.0"

MIN_OCCURRENCES_FOR_SLOT_CHECK: int = 6
"""Below this many occurrences, an attribute sitting in one slot is a small-sample
artifact rather than a generator bug, and flagging it would refuse sound sets."""


def tokens_per_image(canvas: int = CANVAS) -> int:
    """Image tokens per image under Qwen2-VL: 14 pixel patches, merged 2 by 2."""
    if canvas % 28 != 0:
        raise ValueError(
            f"canvas {canvas} is not a multiple of 28, so the merged patch grid is "
            "not square and the token count per image is not what this experiment "
            "pins it to"
        )
    return (canvas // 28) ** 2


@dataclass(frozen=True)
class Scene:
    colour: str
    shape: str
    cx: int
    cy: int
    radius: int

    def describe(self) -> str:
        return f"{self.colour} {self.shape}"

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Item:
    item_id: str
    seed: int
    mode: str
    scenes: Tuple[Scene, ...]
    paths: Tuple[str, ...]

    @property
    def n_images(self) -> int:
        return len(self.scenes)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "seed": self.seed,
            "mode": self.mode,
            "scenes": [scene.as_dict() for scene in self.scenes],
            "paths": list(self.paths),
        }


def _polygon(shape: str, cx: float, cy: float, r: float) -> List[Tuple[float, float]]:
    if shape == "square":
        return [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]
    if shape == "diamond":
        return [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    if shape == "triangle":
        dx = r * math.cos(math.radians(30))
        dy = r * math.sin(math.radians(30))
        return [(cx, cy - r), (cx + dx, cy + dy), (cx - dx, cy + dy)]
    if shape == "hexagon":
        return [
            (
                cx + r * math.cos(math.radians(60 * i - 90)),
                cy + r * math.sin(math.radians(60 * i - 90)),
            )
            for i in range(6)
        ]
    if shape == "star":
        points: List[Tuple[float, float]] = []
        for i in range(10):
            radius = r if i % 2 == 0 else r * 0.45
            angle = math.radians(36 * i - 90)
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        return points
    raise ValueError(f"no polygon for shape {shape!r}")


def draw_scene(scene: Scene, canvas: int = CANVAS) -> Image.Image:
    """Render one scene. The same Scene always gives the same pixels."""
    image = Image.new("RGB", (canvas, canvas), BACKGROUND)
    draw = ImageDraw.Draw(image)
    fill = COLOURS[scene.colour]
    r = scene.radius
    if scene.shape == "circle":
        draw.ellipse([scene.cx - r, scene.cy - r, scene.cx + r, scene.cy + r], fill=fill)
    else:
        draw.polygon(_polygon(scene.shape, scene.cx, scene.cy, r), fill=fill)
    return image


def _sample_scene(rng: random.Random, colour: str, shape: str, canvas: int) -> Scene:
    radius = rng.randint(RADIUS_MIN, RADIUS_MAX)
    low = radius + MARGIN
    high = canvas - radius - MARGIN
    return Scene(
        colour=colour,
        shape=shape,
        cx=rng.randint(low, high),
        cy=rng.randint(low, high),
        radius=radius,
    )


def _scenes_for_mode(rng: random.Random, mode: str, canvas: int) -> Tuple[Scene, ...]:
    """Sample the scenes for one item under the given mode.

    For ``identical_nuisance``, the second scene is resampled until its position and
    radius actually differ from the first; otherwise this mode would silently
    collapse into ``identical_byte`` on some seeds and the two conditions would stop
    being different conditions.
    """
    if mode == "distinct":
        colours = rng.sample(sorted(COLOURS), 2)
        shapes = rng.sample(list(SHAPES), 2)
        return tuple(
            _sample_scene(rng, colours[i], shapes[i], canvas) for i in range(2)
        )
    if mode == "three_distinct":
        colours = rng.sample(sorted(COLOURS), 3)
        shapes = rng.sample(list(SHAPES), 3)
        return tuple(
            _sample_scene(rng, colours[i], shapes[i], canvas) for i in range(3)
        )
    if mode == "identical_nuisance":
        colour = rng.choice(sorted(COLOURS))
        shape = rng.choice(list(SHAPES))
        first = _sample_scene(rng, colour, shape, canvas)
        for _ in range(64):
            second = _sample_scene(rng, colour, shape, canvas)
            if (second.cx, second.cy, second.radius) != (first.cx, first.cy, first.radius):
                return (first, second)
        raise RuntimeError("could not draw a differing nuisance scene")
    if mode == "identical_byte":
        colour = rng.choice(sorted(COLOURS))
        shape = rng.choice(list(SHAPES))
        scene = _sample_scene(rng, colour, shape, canvas)
        return (scene, scene)
    raise ValueError(f"unknown mode {mode!r}; the modes are {list(MODES)}")


def build_items(
    n: int, seed: int, mode: str = "distinct", canvas: int = CANVAS
) -> List[Item]:
    """Build ``n`` items. Item i uses ``seed + i``, so a set is extensible in place."""
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; the modes are {list(MODES)}")
    prefix = {
        "distinct": "idx",
        "identical_nuisance": "icn",
        "identical_byte": "icb",
        "three_distinct": "id3",
    }[mode]
    items: List[Item] = []
    for i in range(n):
        rng = random.Random(seed + i)
        scenes = _scenes_for_mode(rng, mode, canvas)
        digest = hashlib.sha256(
            json.dumps(
                [scene.as_dict() for scene in scenes] + [mode], sort_keys=True
            ).encode()
        ).hexdigest()[:12]
        item_id = f"{prefix}-{i:04d}-{digest}"
        items.append(
            Item(
                item_id=item_id,
                seed=seed + i,
                mode=mode,
                scenes=scenes,
                paths=tuple(
                    f"images/{item_id}_img{j}.png" for j in range(len(scenes))
                ),
            )
        )
    return items


def check_set(items: Sequence[Item], mode: str) -> Dict[str, Any]:
    """Set-level preconditions. Every one of these can fail on a real mistake.

    The exact input that makes each fail is named in the message it raises through
    ``write_set``. A dedicated test constructs a set that violates the
    colour-degeneracy check and asserts this refuses it.

    The slot-balance check below is a generation sanity check, not the experiment's
    guarantee: the guarantee is that every cell is run in BOTH presentation orders,
    so every image occupies every slot at run time whatever the manifest says. The
    check is still worth having, because a generator bug that pinned an attribute to
    a slot would also indicate the sampler is broken. It only fires on attributes
    with enough occurrences to make one-sidedness meaningful; below that it is a
    small-sample artifact, not a bug.
    """
    problems: List[str] = []
    if len({item.item_id for item in items}) != len(items):
        problems.append("duplicate item_id")
    for item in items:
        if item.mode != mode:
            problems.append(f"{item.item_id}: mode {item.mode} in a {mode} set")
        if mode in ("distinct", "three_distinct"):
            colours = [scene.colour for scene in item.scenes]
            shapes = [scene.shape for scene in item.scenes]
            if len(set(colours)) != len(colours):
                problems.append(f"{item.item_id}: repeated colour {colours}")
            if len(set(shapes)) != len(shapes):
                problems.append(f"{item.item_id}: repeated shape {shapes}")
        else:
            colours = {scene.colour for scene in item.scenes}
            shapes = {scene.shape for scene in item.scenes}
            if len(colours) != 1 or len(shapes) != 1:
                problems.append(
                    f"{item.item_id}: identical-content item has {colours} {shapes}"
                )
            if mode == "identical_nuisance":
                geoms = {(s.cx, s.cy, s.radius) for s in item.scenes}
                if len(geoms) != len(item.scenes):
                    problems.append(
                        f"{item.item_id}: nuisance factors did not differ, so this "
                        "item is byte identical and belongs in the other mode"
                    )
            if mode == "identical_byte":
                if len({(s.cx, s.cy, s.radius) for s in item.scenes}) != 1:
                    problems.append(f"{item.item_id}: byte mode scenes differ")

    if mode in ("distinct", "three_distinct"):
        counts: Dict[str, Dict[str, Dict[int, int]]] = {"colour": {}, "shape": {}}
        for item in items:
            for slot, scene in enumerate(item.scenes):
                for kind, value in (("colour", scene.colour), ("shape", scene.shape)):
                    bucket = counts[kind].setdefault(value, {})
                    bucket[slot] = bucket.get(slot, 0) + 1
        for kind, table in counts.items():
            for value, bucket in sorted(table.items()):
                total = sum(bucket.values())
                if total >= MIN_OCCURRENCES_FOR_SLOT_CHECK and len(bucket) < 2:
                    problems.append(
                        f"{kind} {value} appears {total} times and only ever in slot "
                        f"{sorted(bucket)}"
                    )
        report_counts = {
            kind: {value: dict(sorted(bucket.items())) for value, bucket in table.items()}
            for kind, table in counts.items()
        }
    else:
        report_counts = {}
    return {
        "ok": not problems,
        "problems": problems,
        "n_items": len(items),
        "mode": mode,
        "slot_counts": report_counts,
        "min_occurrences_for_slot_check": MIN_OCCURRENCES_FOR_SLOT_CHECK,
    }


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_set(
    outdir: Path,
    n: int,
    seed: int,
    mode: str = "distinct",
    canvas: int = CANVAS,
    fit_fraction: float = 0.4,
) -> Dict[str, Any]:
    """Render the set, write the manifest, and fix the fit/test split ON DISK.

    The split is written here, before any model has been run, so that the direction
    fitting set and the test set cannot be chosen after a number has been seen. Both
    id lists go into ``split.json`` and are copied into every Part B artifact.
    """
    outdir = Path(outdir)
    (outdir / "images").mkdir(parents=True, exist_ok=True)
    items = build_items(n, seed, mode=mode, canvas=canvas)
    report = check_set(items, mode)
    if not report["ok"]:
        raise ValueError(f"stimulus set failed its own preconditions: {report}")

    byte_identity: List[bool] = []
    for item in items:
        for scene, rel in zip(item.scenes, item.paths):
            draw_scene(scene, canvas).save(outdir / rel)
        digests = [_sha256_file(outdir / rel) for rel in item.paths]
        byte_identity.append(len(set(digests)) == 1)

    if mode == "identical_byte" and not all(byte_identity):
        raise ValueError(
            "identical_byte mode produced files that are not byte identical. The "
            "condition's whole claim is that the slots differ in nothing visual, so "
            "this refuses rather than reporting a weaker condition under the "
            "stronger name."
        )
    if mode in ("distinct", "three_distinct", "identical_nuisance") and any(byte_identity):
        raise ValueError(
            f"{mode} produced a byte-identical pair, which that mode forbids"
        )

    n_fit = max(2, int(round(n * fit_fraction)))
    if n_fit >= n:
        raise ValueError(
            f"fit_fraction {fit_fraction} leaves no test items out of {n}. The fit "
            "set and the test set must be disjoint and both non-empty."
        )
    fit_ids = [item.item_id for item in items[:n_fit]]
    test_ids = [item.item_id for item in items[n_fit:]]
    if set(fit_ids) & set(test_ids):
        raise AssertionError("fit and test overlap")

    with (outdir / "manifest.jsonl").open("w", encoding="utf-8") as handle:
        for item in items:
            handle.write(json.dumps(item.as_dict(), sort_keys=True) + "\n")

    split = {
        "generator_version": GENERATOR_VERSION,
        "mode": mode,
        "canvas": canvas,
        "tokens_per_image_expected": tokens_per_image(canvas),
        "background": list(BACKGROUND),
        "seed": seed,
        "n_items": n,
        "n_images_per_item": items[0].n_images if items else 0,
        "fit_ids": fit_ids,
        "test_ids": test_ids,
        "check": report,
        "all_pairs_byte_identical": bool(items) and all(byte_identity),
    }
    (outdir / "split.json").write_text(
        json.dumps(split, indent=2, sort_keys=True), encoding="utf-8"
    )
    return split


def load_items(setdir: Path) -> List[Item]:
    items: List[Item] = []
    with (Path(setdir) / "manifest.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            items.append(
                Item(
                    item_id=row["item_id"],
                    seed=row["seed"],
                    mode=row["mode"],
                    scenes=tuple(Scene(**s) for s in row["scenes"]),
                    paths=tuple(row["paths"]),
                )
            )
    return items


def load_split(setdir: Path) -> Dict[str, Any]:
    return json.loads((Path(setdir) / "split.json").read_text(encoding="utf-8"))


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="generate an idxbind stimulus set")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--mode", default="distinct", choices=list(MODES))
    ap.add_argument("--canvas", type=int, default=CANVAS)
    ap.add_argument("--fit-fraction", type=float, default=0.4)
    args = ap.parse_args(argv)
    split = write_set(
        Path(args.out),
        args.n,
        args.seed,
        mode=args.mode,
        canvas=args.canvas,
        fit_fraction=args.fit_fraction,
    )
    printable = dict(split)
    printable["fit_ids"] = printable["fit_ids"][:3] + ["..."]
    printable["test_ids"] = printable["test_ids"][:3] + ["..."]
    print(json.dumps(printable, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
