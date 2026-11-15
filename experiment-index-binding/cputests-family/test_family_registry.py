"""The registry refuses what it does not know, LOUDLY.

The defect this guards against is not a crash. It is a run that quietly renders Qwen
chat tags into a LLaVA prompt, finds no image spans or finds two runs of the wrong
length, and produces a number stamped with the model id that was requested. Every
entry point into the registry therefore raises on an unknown input rather than falling
back to the default.
"""

from __future__ import annotations

import pytest

from idxbind import models as families
from idxbind.models import FamilyError


def test_get_family_refuses_an_unknown_key():
    with pytest.raises(FamilyError) as error:
        families.get_family("internvl2")
    assert "unknown model family" in str(error.value)
    assert "llava15" in str(error.value) and "qwen2vl" in str(error.value)
    assert "llava_onevision" in str(error.value)
    assert "smolvlm2" in str(error.value)
    assert "idefics3" in str(error.value)


@pytest.mark.parametrize(
    "bad", [None, 42, "", "qwen", "QWEN2VL ", ["qwen2vl"]]
)
def test_get_family_refuses_junk(bad):
    with pytest.raises(FamilyError):
        families.get_family(bad)


def test_family_for_model_id_refuses_an_unclaimed_id():
    with pytest.raises(FamilyError) as error:
        families.family_for_model_id("OpenGVLab/InternVL2-8B")
    message = str(error.value)
    assert "no adapter claims" in message
    assert "Do not run this id on the Qwen adapter" in message


@pytest.mark.parametrize(
    "model_id,key",
    [
        ("Qwen/Qwen2-VL-7B-Instruct", "qwen2vl"),
        ("Qwen/Qwen2.5-VL-3B-Instruct", "qwen2vl"),
        ("llava-hf/llava-1.5-7b-hf", "llava15"),
        ("LLAVA-HF/LLAVA-1.5-13B-HF", "llava15"),
        ("llava-hf/llava-onevision-qwen2-7b-ov-hf", "llava_onevision"),
        ("llava-hf/llava-onevision-qwen2-0.5b-ov-hf", "llava_onevision"),
        ("LLAVA-HF/LLAVA-ONEVISION-QWEN2-7B-OV-HF", "llava_onevision"),
        ("HuggingFaceTB/SmolVLM2-2.2B-Instruct", "smolvlm2"),
        ("huggingfacetb/smolvlm2-2.2b-instruct", "smolvlm2"),
        ("HuggingFaceM4/Idefics3-8B-Llama3", "idefics3"),
        ("huggingfacem4/idefics3-8b-llama3", "idefics3"),
    ],
)
def test_family_for_model_id_claims_what_it_should(model_id, key):
    assert families.family_for_model_id(model_id).key == key


def test_llava_is_not_claimed_by_the_qwen_adapter():
    """The specific silent failure: a LLaVA id resolving to the Qwen template."""
    family = families.family_for_model_id("llava-hf/llava-1.5-7b-hf")
    assert family.image_token == "<image>"
    assert "<|image_pad|>" not in family.build_prompt_text("Q?", n_images=2)


def test_an_overriding_family_cannot_be_activated_without_a_derived_count():
    with pytest.raises(FamilyError) as error:
        families.set_active("llava15")
    assert "derived from the processor" in str(error.value)


@pytest.mark.parametrize("bad", [0, -1, -576])
def test_a_nonpositive_token_count_is_refused(bad):
    with pytest.raises(FamilyError):
        families.set_active("llava15", tokens_per_image=bad)


def test_activation_switches_the_template_and_the_expected_count():
    """The caller's canvas-derived 256 is replaced, not believed, once LLaVA is active."""
    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256

    families.set_active("llava15", tokens_per_image=576)
    assert families.active_key() == "llava15"
    assert families.resolve_expected_tokens(256) == 576

    families.reset_active()
    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256


def test_the_qwen_family_never_overrides_the_caller_count():
    """Because that is what makes the Qwen path byte identical."""
    assert families.QWEN2VL.overrides_token_count is False
    families.set_active("qwen2vl")
    for requested in (16, 256, 576):
        assert families.resolve_expected_tokens(requested) == requested


def test_the_stamp_names_the_family_for_a_non_default_family():
    families.set_active("llava15", tokens_per_image=576)
    scope = families.active_scope("llava-hf/llava-1.5-7b-hf")
    assert scope["family"] == "llava15"
    assert scope["tokens_per_image_derived"] == 576
    assert scope["supports_mrope"] is False
    assert "never pooled" in scope["scope_note"]


def test_no_family_claims_a_prefix_of_another():
    prefixes = [
        (family.key, prefix)
        for family in families.REGISTRY.values()
        for prefix in family.model_id_prefixes
    ]
    for key_a, prefix_a in prefixes:
        for key_b, prefix_b in prefixes:
            if key_a == key_b:
                continue
            assert not prefix_a.startswith(prefix_b), (
                f"{key_a}'s prefix {prefix_a!r} is claimed by {key_b} as well, so "
                "which adapter a model id resolves to depends on dict order"
            )


# --------------------------------------------------------------------------- #
# the third family
# --------------------------------------------------------------------------- #


def test_the_two_llava_families_are_not_confused_with_each_other():
    """They share the literal ``<image>`` and share NOTHING else that matters."""
    ov = families.family_for_model_id("llava-hf/llava-onevision-qwen2-7b-ov-hf")
    fifteen = families.family_for_model_id("llava-hf/llava-1.5-7b-hf")
    assert ov.key != fifteen.key
    assert ov.image_token == fifteen.image_token == "<image>"
    # the templates are not close, and neither is the id of that shared literal
    assert ov.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>user ")
    assert fifteen.build_prompt_text("Q?", n_images=2).startswith("USER: ")
    assert "USER:" not in ov.build_prompt_text("Q?", n_images=2)


def test_the_onevision_family_cannot_be_activated_without_a_derived_count():
    with pytest.raises(FamilyError) as error:
        families.set_active("llava_onevision")
    assert "derived from the processor" in str(error.value)


def test_activating_the_onevision_family_replaces_the_expected_count():
    families.set_active("llava_onevision", tokens_per_image=3699)
    assert families.active_key() == "llava_onevision"
    assert families.resolve_expected_tokens(256) == 3699
    families.reset_active()
    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256


def test_the_stamp_names_the_onevision_family():
    families.set_active("llava_onevision", tokens_per_image=3699)
    scope = families.active_scope("llava-hf/llava-onevision-qwen2-7b-ov-hf")
    assert scope["family"] == "llava_onevision"
    assert scope["image_token"] == "<image>"
    assert scope["tokens_per_image_derived"] == 3699
    assert scope["supports_mrope"] is False
    assert "never pooled" in scope["scope_note"]
    assert "ANYRES" in scope["scope_note"]


def test_the_registry_holds_exactly_the_three_known_families():
    assert families.family_keys() == [
        "idefics3", "llava15", "llava_onevision", "qwen2vl", "smolvlm2"
    ]
    assert families.DEFAULT_FAMILY.key == "qwen2vl"


# --------------------------------------------------------------------------- #
# the fourth family
# --------------------------------------------------------------------------- #


def test_smolvlm_v1_and_the_other_sizes_are_NOT_claimed():
    """Only the 2.2B repository was verified, so only it is claimed.

    SmolVLM v1 is a different template and a different processor version, and an
    unverified id resolving to this adapter is exactly the silent failure the
    registry exists to prevent.
    """
    for unclaimed in (
        "HuggingFaceTB/SmolVLM-Instruct",
        "HuggingFaceTB/SmolVLM2-500M-Video-Instruct",
        "HuggingFaceTB/SmolVLM2-256M-Video-Instruct",
    ):
        with pytest.raises(FamilyError, match="no adapter claims"):
            families.family_for_model_id(unclaimed)


def test_the_smolvlm2_family_cannot_be_activated_without_a_derived_count():
    with pytest.raises(FamilyError) as error:
        families.set_active("smolvlm2")
    assert "derived from the processor" in str(error.value)


def test_activating_the_smolvlm2_family_replaces_the_expected_count():
    families.set_active("smolvlm2", tokens_per_image=81)
    assert families.active_key() == "smolvlm2"
    assert families.resolve_expected_tokens(256) == 81
    families.reset_active()
    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256


def test_the_stamp_names_the_smolvlm2_family():
    families.set_active("smolvlm2", tokens_per_image=81)
    scope = families.active_scope("HuggingFaceTB/SmolVLM2-2.2B-Instruct")
    assert scope["family"] == "smolvlm2"
    assert scope["image_token"] == "<image>"
    assert scope["tokens_per_image_derived"] == 81
    assert scope["supports_mrope"] is False
    assert "never pooled" in scope["scope_note"]
    assert "PIXEL SHUFFLE" in scope["scope_note"]
    # the scope note must carry the splitting caveat, because that is the one thing
    # about this family that a reader of an artifact stamp has to know
    assert "IMAGE SPLITTING" in scope["scope_note"]


def test_the_three_image_token_families_are_not_confused_with_each_other():
    """They share the literal ``<image>`` and share NOTHING else that matters."""
    smol = families.family_for_model_id("HuggingFaceTB/SmolVLM2-2.2B-Instruct")
    ov = families.family_for_model_id("llava-hf/llava-onevision-qwen2-7b-ov-hf")
    fifteen = families.family_for_model_id("llava-hf/llava-1.5-7b-hf")
    assert len({smol.key, ov.key, fifteen.key}) == 3
    assert smol.image_token == ov.image_token == fifteen.image_token == "<image>"
    assert smol.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>User:")
    assert ov.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>user ")
    assert fifteen.build_prompt_text("Q?", n_images=2).startswith("USER: ")


def test_only_llava_onevision_requires_a_separator():
    """The merged-span hazard is a property of ONE family, and it is recorded per family."""
    flags = {
        key: getattr(families.get_family(key), "requires_separator_between_images", False)
        for key in families.family_keys()
    }
    assert flags == {
        "idefics3": False,
        "llava15": False,
        "llava_onevision": True,
        "qwen2vl": False,
        "smolvlm2": False,
    }


# --------------------------------------------------------------------------- #
# the fifth family
# --------------------------------------------------------------------------- #


def test_idefics2_and_the_earlier_idefics_repositories_are_NOT_claimed():
    """Only Idefics3 8B was verified. Idefics2 is a different processor and template."""
    for unclaimed in (
        "HuggingFaceM4/idefics2-8b",
        "HuggingFaceM4/idefics-80b-instruct",
        "HuggingFaceM4/Idefics3-8B",   # no such repository, and the prefix needs 8b
    ):
        if unclaimed.lower().startswith("huggingfacem4/idefics3-8b"):
            # the claimed prefix is deliberately broad enough to cover the -Llama3
            # suffix, so this id DOES resolve; asserted rather than skipped
            assert families.family_for_model_id(unclaimed).key == "idefics3"
            continue
        with pytest.raises(FamilyError, match="no adapter claims"):
            families.family_for_model_id(unclaimed)


def test_the_idefics3_family_cannot_be_activated_without_a_derived_count():
    with pytest.raises(FamilyError) as error:
        families.set_active("idefics3")
    assert "derived from the processor" in str(error.value)


def test_activating_the_idefics3_family_replaces_the_expected_count():
    families.set_active("idefics3", tokens_per_image=169)
    assert families.active_key() == "idefics3"
    assert families.resolve_expected_tokens(256) == 169
    families.reset_active()
    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256


def test_the_stamp_names_the_idefics3_family():
    families.set_active("idefics3", tokens_per_image=169)
    scope = families.active_scope("HuggingFaceM4/Idefics3-8B-Llama3")
    assert scope["family"] == "idefics3"
    assert scope["image_token"] == "<image>"
    assert scope["tokens_per_image_derived"] == 169
    assert scope["supports_mrope"] is False
    assert "never pooled" in scope["scope_note"]
    assert "PIXEL SHUFFLE" in scope["scope_note"]
    assert "IMAGE SPLITTING" in scope["scope_note"]


def test_the_two_pixel_shuffle_families_are_not_confused_with_each_other():
    """Relatives with the same shape and no shared constant. This is the copy hazard."""
    smol = families.family_for_model_id("HuggingFaceTB/SmolVLM2-2.2B-Instruct")
    idef = families.family_for_model_id("HuggingFaceM4/Idefics3-8B-Llama3")
    assert smol.key != idef.key
    assert smol.image_token == idef.image_token == "<image>"
    assert smol.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>User:")
    assert idef.build_prompt_text("Q?", n_images=2).startswith("<|begin_of_text|>User:")
    assert smol.build_prompt_text("Q?", n_images=2) != idef.build_prompt_text(
        "Q?", n_images=2
    )


@pytest.mark.parametrize(
    "model_id,class_name",
    [
        ("Qwen/Qwen2-VL-7B-Instruct", "Qwen2VLForConditionalGeneration"),
        ("Qwen/Qwen2.5-VL-3B-Instruct", "Qwen2_5_VLForConditionalGeneration"),
    ],
)
def test_qwen_loader_selects_the_checkpoint_architecture(monkeypatch, model_id, class_name):
    import sys
    from types import SimpleNamespace
    from unittest.mock import Mock

    qwen2 = Mock()
    qwen25 = Mock()
    processor = Mock()
    classes = {
        "Qwen2VLForConditionalGeneration": qwen2,
        "Qwen2_5_VLForConditionalGeneration": qwen25,
    }
    monkeypatch.setitem(sys.modules, "transformers", SimpleNamespace(
        AutoProcessor=processor, **classes
    ))

    model, actual_processor = families.family_for_model_id(model_id).load(model_id, "dtype")

    classes[class_name].from_pretrained.assert_called_once_with(
        model_id, dtype="dtype", device_map={"": 0}
    )
    other = qwen25 if class_name == "Qwen2VLForConditionalGeneration" else qwen2
    other.from_pretrained.assert_not_called()
    model.eval.assert_called_once_with()
    assert actual_processor is processor.from_pretrained.return_value
