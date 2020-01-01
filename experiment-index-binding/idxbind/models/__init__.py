"""The family registry, and the one piece of global state in this package.

There is exactly one active family at a time, because there is exactly one model
loaded at a time, and the alternative was threading a family argument through
``engine.prepare``, ``Runner.encode`` and every driver, which is a large diff through
code whose outputs are already banked. The default is Qwen2-VL, which is what every
existing call site got before this module existed, so an unmodified run is
byte identical to the pre-port run and ``cputests-family/test_qwen_path_unchanged.py``
holds that.

THE REGISTRY REFUSES AN UNKNOWN FAMILY LOUDLY. ``get_family`` and
``family_for_model_id`` both raise ``FamilyError`` naming the known keys. Silently
defaulting an unrecognised model id to Qwen would produce a run that located zero
image spans, or worse, located them with the wrong pinned count, and the artifact
would still be stamped with the model id that was requested.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .base import Family, FamilyError
from .idefics3 import Idefics3Family
from .llava15 import Llava15Family
from .llava_onevision import LlavaOnevisionFamily
from .qwen2vl import Qwen2VLFamily
from .smolvlm2 import SmolVLM2Family

__all__ = [
    "Family",
    "FamilyError",
    "REGISTRY",
    "get_family",
    "family_for_model_id",
    "family_keys",
    "set_active",
    "active",
    "active_key",
    "reset_active",
    "resolve_expected_tokens",
    "active_scope",
]

QWEN2VL = Qwen2VLFamily()
LLAVA15 = Llava15Family()
#: The anyres family: its token count per image is a function of the
#: INPUT RESOLUTION and not of a fixed crop, so it overrides the caller's count like
#: LLaVA 1.5 does, but the number it overrides with has to be re-derived whenever the
#: canvas changes. See ``llava_onevision.py`` for the two count regimes and for the
#: merged-span hazard that makes a non-empty ``filler_mid`` mandatory on this family.
LLAVA_ONEVISION = LlavaOnevisionFamily()
#: The FOURTH family and the architecturally most distant one: it is
#: the only registered model that differs from Qwen2-VL on BOTH halves, a SigLIP tower
#: with a pixel shuffle connector on top of a SmolLM2 (Llama) decoder. It overrides the
#: caller's token count like both LLaVAs do, with a count that is fixed at 81 and
#: independent of the canvas ONCE ITS TILING IS SWITCHED OFF. See ``smolvlm2.py``: its
#: ``pin_processor`` sets ``do_image_splitting = False``, without which each picture
#: realises seventeen runs of image tokens instead of one. Unlike LLaVA-OneVision it
#: has NO merged-span hazard, so no separator is required.
SMOLVLM2 = SmolVLM2Family()
#: Added alongside SmolVLM2, whose ancestor it is. Same structural shape:
#: the shipped processor tiles each picture into seventeen runs and its ``pin_processor``
#: turns that off, and it has no merged-span hazard. Different constants throughout:
#: 364 pixel tiles, scale factor 2, 169 tokens per picture, a ``<|begin_of_text|>``
#: header and image token id 128257. It differs from Qwen2-VL on both halves, like
#: SmolVLM2, and holds the connector type constant while changing the decoder to
#: Llama 3, which is the useful contrast between the two.
IDEFICS3 = Idefics3Family()

REGISTRY: Dict[str, Family] = {
    QWEN2VL.key: QWEN2VL,
    LLAVA15.key: LLAVA15,
    LLAVA_ONEVISION.key: LLAVA_ONEVISION,
    SMOLVLM2.key: SMOLVLM2,
    IDEFICS3.key: IDEFICS3,
}

DEFAULT_FAMILY: Family = QWEN2VL

_active: Family = DEFAULT_FAMILY
_active_tokens_per_image: Optional[int] = None


def family_keys() -> List[str]:
    return sorted(REGISTRY)


def get_family(key: Any) -> Family:
    """Look a family up by key. Refuses anything else, loudly."""
    if isinstance(key, Family):
        return key
    if not isinstance(key, str) or key not in REGISTRY:
        raise FamilyError(
            f"unknown model family {key!r}. Known families are {family_keys()}. "
            "Refusing rather than defaulting to Qwen2-VL: a wrong family locates the "
            "wrong image spans and still produces a plausible looking number."
        )
    return REGISTRY[key]


def family_for_model_id(model_id: str) -> Family:
    """The family that claims this model id. Refuses an unclaimed id, loudly."""
    lowered = str(model_id).lower()
    for family in REGISTRY.values():
        for prefix in family.model_id_prefixes:
            if lowered.startswith(prefix):
                return family
    known = {f.key: list(f.model_id_prefixes) for f in REGISTRY.values()}
    raise FamilyError(
        f"no adapter claims the model id {model_id!r}. Claimed prefixes are {known}. "
        "Write an adapter, verify its chat template byte for byte against "
        "apply_chat_template and its tokens per image against the processor, and "
        "register it. Do not run this id on the Qwen adapter."
    )


def set_active(family: Any, tokens_per_image: Optional[int] = None) -> Family:
    """Make ``family`` the active adapter for template and span resolution.

    ``tokens_per_image`` is the count DERIVED from the live processor at load time.
    It is stored only for families that override the caller's pinned expectation, and
    for those families it must be supplied: the alternative is believing a canvas
    derived number that has nothing to do with the model.
    """
    global _active, _active_tokens_per_image
    resolved = get_family(family)
    if resolved.overrides_token_count and tokens_per_image is None:
        raise FamilyError(
            f"family {resolved.key} fixes its own token count per image, so it must "
            "be derived from the processor and passed here, not inferred from the "
            "canvas"
        )
    if tokens_per_image is not None and int(tokens_per_image) <= 0:
        raise FamilyError(f"tokens_per_image {tokens_per_image} is not positive")
    _active = resolved
    _active_tokens_per_image = (
        int(tokens_per_image) if tokens_per_image is not None else None
    )
    return _active


def active() -> Family:
    return _active


def active_key() -> str:
    return _active.key


def reset_active() -> Family:
    """Back to Qwen2-VL. Tests call this so no test can leak state into another."""
    return set_active(DEFAULT_FAMILY)


def resolve_expected_tokens(requested: int) -> int:
    """The count ``spans.image_spans`` must assert against.

    For Qwen2-VL this is the caller's pinned canvas derived number, unchanged, which
    is why the Qwen path is byte identical. For a family whose token count is a
    property of the model, the caller's number is replaced by the derived one, and
    the assertion in ``image_spans`` is still executed against the realised ids on
    every encode. Replacing the expectation is not the same as dropping it.
    """
    if _active.overrides_token_count and _active_tokens_per_image is not None:
        return _active_tokens_per_image
    return int(requested)


def active_scope(model_id: str) -> Dict[str, Any]:
    """The family half of an artifact stamp."""
    return {
        "family": _active.key,
        "image_token": _active.image_token,
        "tokens_per_image_derived": _active_tokens_per_image,
        "supports_mrope": _active.supports_mrope,
        "scope_note": _active.scope_note(model_id),
    }
