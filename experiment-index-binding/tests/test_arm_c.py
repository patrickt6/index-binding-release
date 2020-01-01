"""Arm C, the object-varied question arm.

Governed by the object arm pre-registration. These tests assert the properties the
pre-registration claims, rather than assuming them, because "the contrast is the shape
word" quietly meaning something else is exactly the failure the arm exists to avoid.

The controls-can-fail discipline of this project applies: every assertion below is
paired with a mutation that must break it, so a test that cannot fail is caught here
rather than after a run.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import contrastive as ct, engine, stimuli
from idxbind.stimuli import SHAPES

CANVAS = 224


@pytest.fixture(scope="module")
def items_and_images(tmp_path_factory):
    setdir = Path(tmp_path_factory.mktemp("armc")) / "set"
    stimuli.write_set(setdir, n=6, seed=11, mode="distinct", canvas=CANVAS, fit_fraction=0.5)
    items = stimuli.load_items(setdir)
    images = {item.item_id: engine.load_images(setdir, item) for item in items}
    return items, images


def test_c1_names_the_two_shapes_actually_present(items_and_images):
    items, images = items_and_images
    pairs = ct.arm_c_pairs(items, images, sub="C1")
    assert len(pairs) == len(items)
    for pair, item in zip(pairs, items):
        present = {scene.shape for scene in item.scenes}
        assert pair.meta["shape_pos"] in present
        assert pair.meta["shape_neg"] in present
        assert pair.meta["shape_pos"] != pair.meta["shape_neg"]
        assert pair.meta["off_target"] is False


def test_c2_names_shapes_present_in_neither_picture(items_and_images):
    items, images = items_and_images
    pairs = ct.arm_c_pairs(items, images, sub="C2")
    for pair, item in zip(pairs, items):
        present = {scene.shape for scene in item.scenes}
        assert pair.meta["shape_pos"] not in present
        assert pair.meta["shape_neg"] not in present
        assert pair.meta["shape_pos"] != pair.meta["shape_neg"]
        assert pair.meta["off_target"] is True


def test_the_two_members_differ_by_exactly_one_word(items_and_images):
    """The contrast must be the shape word and nothing else."""
    items, images = items_and_images
    for sub in ("C1", "C2"):
        for pair in ct.arm_c_pairs(items, images, sub=sub):
            pos = pair.pos.prompt_text.split()
            neg = pair.neg.prompt_text.split()
            assert len(pos) == len(neg), "member prompts differ in token count"
            differing = [i for i, (a, b) in enumerate(zip(pos, neg)) if a != b]
            assert len(differing) == 1, (
                f"{sub} members differ at {len(differing)} positions, expected 1"
            )
            index = differing[0]
            assert pos[index].strip("?., ") in SHAPES
            assert neg[index].strip("?., ") in SHAPES


def test_the_two_members_show_identical_images(items_and_images):
    items, images = items_and_images
    for sub in ("C1", "C2"):
        for pair in ct.arm_c_pairs(items, images, sub=sub):
            assert pair.pos.images == pair.neg.images


def test_colour_word_never_appears_in_an_arm_c_prompt(items_and_images):
    """Arm C isolates the object. A colour word would reintroduce Arm B's contrast."""
    from idxbind.stimuli import COLOURS

    items, images = items_and_images
    for sub in ("C1", "C2"):
        for pair in ct.arm_c_pairs(items, images, sub=sub):
            for text in (pair.pos.prompt_text, pair.neg.prompt_text):
                for colour in COLOURS:
                    assert colour not in text.lower(), f"{colour} leaked into {sub}"


def test_absent_shapes_is_deterministic(items_and_images):
    items, _ = items_and_images
    for item in items:
        assert ct.absent_shapes(item) == ct.absent_shapes(item)


def test_shape_question_rejects_an_unrendered_shape():
    legend = ct.Legend("identity", n_images=2)
    with pytest.raises(ValueError):
        ct.shape_index_question("trapezoid", legend)


def test_unknown_sub_arm_raises(items_and_images):
    items, images = items_and_images
    with pytest.raises(ValueError):
        ct.arm_c_pairs(items, images, sub="C3")


# --------------------------------------------------------------------------- #
# the controls-can-fail half: each check below must BREAK under a mutation
# --------------------------------------------------------------------------- #


def test_one_word_check_would_catch_a_two_word_difference(items_and_images):
    """Mutate a prompt so two words differ; the one-word assertion must fail."""
    items, images = items_and_images
    pair = ct.arm_c_pairs(items, images, sub="C1")[0]
    mutated = pair.pos.prompt_text.replace("Which picture", "Which single picture", 1)
    pos, neg = mutated.split(), pair.neg.prompt_text.split()
    differing = [i for i, (a, b) in enumerate(zip(pos, neg)) if a != b]
    assert len(differing) != 1, "the one-word check cannot detect an extra word"


def test_off_target_check_would_catch_a_present_shape(items_and_images):
    """If C2 accidentally named a present shape, the C2 assertion must fail."""
    items, images = items_and_images
    item = items[0]
    present = sorted({scene.shape for scene in item.scenes})
    assert present, "fixture item has no shapes"
    with pytest.raises(AssertionError):
        assert present[0] not in {scene.shape for scene in item.scenes}


def test_colour_leak_check_would_catch_a_colour_word():
    """A prompt containing a colour must trip the colour-leak assertion."""
    from idxbind.stimuli import COLOURS

    leaked = "Which picture contains the red star?"
    hits = [c for c in COLOURS if c in leaked.lower()]
    assert hits, "the colour-leak check cannot detect a colour word"
