"""Load Qwen2-VL-7B-Instruct, and refuse every environment that would be quietly wrong.

This is the only module that touches weights. It is imported lazily by the drivers,
never by the library modules and never by the tests, so the whole suite runs on a
machine with no card.

``preflight`` checks CAPABILITIES, not identity. What actually matters is:

* **the transformers major version.** This harness reaches into the Qwen2-VL decoder
  stack by module path (see ``idxbind.hooks.decoder_layers``). The 4.x layout is what
  it was written against; transformers 5.x rearranged that stack and mis-drives the
  hooks, which surfaces as a strange number rather than as an error. This is the real
  reason a wrong environment is dangerous, and it is what is now enforced.
* **a visible CUDA device.** A real battery on CPU is not a battery.
* ``HF_HUB_DISABLE_SYMLINKS`` and ``HF_HUB_OFFLINE``, reported as warnings, since
  whether they are needed depends on the host's HuggingFace cache and token state.

An operator who wants to pin one exact interpreter can set ``IDXBIND_EXPECT_PYTHON``
to that path; it is opt in and it defaults to unset.

The anchor model is Qwen2-VL-7B-Instruct. A second model family is supported so that
a result can be attempted on two families; the loaded id is stamped into every
artifact, and numbers from two different ids are reported side by side and never
pooled into one rate.

Module constants:

``REQUIRED_TRANSFORMERS_MAJOR``
    The transformers major version this harness was written against. A different
    major does not raise on import: it drives the wrong modules and returns a
    plausible wrong number, which is the failure ``preflight`` exists to prevent.
``MINIMUM_TRANSFORMERS``
    The minimum 4.x release accepted. Both model loaders pass ``dtype=`` to
    ``from_pretrained``, which earlier 4.x releases reject with a ``TypeError``, so
    the floor is set where that keyword is available rather than where the model
    classes first appeared.
``HF_ENV_VARS``
    Reported as warnings rather than refusals: whether these are required depends on
    the host's HuggingFace cache and token state, not on the harness.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from .artifacts import public_version

ANCHOR_MODEL_ID = "Qwen/Qwen2-VL-7B-Instruct"
SECOND_FAMILY_MODEL_ID = "llava-hf/llava-1.5-7b-hf"
REQUIRED_TRANSFORMERS_MAJOR = 4
MINIMUM_TRANSFORMERS = (4, 56)
INTERPRETER_PIN_ENV = "IDXBIND_EXPECT_PYTHON"
HF_ENV_VARS = ("HF_HUB_DISABLE_SYMLINKS", "HF_HUB_OFFLINE")

__all__ = [
    "ANCHOR_MODEL_ID",
    "SECOND_FAMILY_MODEL_ID",
    "REQUIRED_TRANSFORMERS_MAJOR",
    "MINIMUM_TRANSFORMERS",
    "LoadError",
    "preflight",
    "load",
    "Loaded",
]


def _version_tuple(text: str) -> Tuple[int, ...]:
    """The leading numeric components of a version string, e.g. '4.57.6.dev0'."""
    parts = []
    for chunk in str(text).split("."):
        digits = ""
        for character in chunk:
            if not character.isdigit():
                break
            digits += character
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


class LoadError(RuntimeError):
    """Refusing to load, because loading would produce a number nobody can read."""


@dataclass
class Loaded:
    model: Any
    processor: Any
    model_id: str
    dtype: str
    is_anchor: bool
    device: str
    family_key: str = "qwen2vl"
    tokens_per_image: Optional[int] = None

    def stamp(self) -> Dict[str, Any]:
        """The model half of an artifact.

        The anchor stamp keys, their order and their wording are fixed, because
        already-written artifacts carry them and a diff in a provenance block is a diff
        a reader has to chase. The family block is emitted only for a NON-default
        family, where the reader needs to be told which adapter produced the spans; an
        artifact without it is a Qwen2-VL artifact.
        """
        from . import models as families

        stamp: Dict[str, Any] = {
            "model_id": self.model_id,
            "is_anchor_model": self.is_anchor,
            "dtype": self.dtype,
            "device": self.device,
            "scope_note": families.active().scope_note(self.model_id),
        }
        if families.active_key() != families.DEFAULT_FAMILY.key:
            stamp.update(families.active_scope(self.model_id))
        return stamp


def preflight(allow_cpu: bool = False) -> Dict[str, Any]:
    """Refuse an environment that cannot produce a comparable number.

    This is a CAPABILITY check. It asks what the environment can do, never who is
    running it, so the harness runs anywhere the requirements are met and its error
    messages name no person, machine or home directory.

    Refuses on: a transformers major version this harness cannot drive correctly, a
    transformers too old to carry the model classes, and a missing CUDA device unless
    ``allow_cpu``. Warns on: the two HuggingFace environment variables, and an unset
    optional interpreter pin's mismatch is a refusal only when the operator set it.

    The returned report is stamped into artifacts, so it records CAPABILITIES and not
    identity. It carries the Python and library versions, with any build tag dropped,
    and never the interpreter path, the pin's value or the device model name. The pin
    is still enforced exactly as before; only whether one was set is reported.
    """
    report: Dict[str, Any] = {"python": sys.version.split()[0], "warnings": []}

    pinned = os.environ.get(INTERPRETER_PIN_ENV)
    if pinned:
        report["interpreter_pin_set"] = True
        if os.path.normcase(os.path.normpath(sys.executable)) != os.path.normcase(
            os.path.normpath(pinned)
        ):
            raise LoadError(
                f"{INTERPRETER_PIN_ENV} is set and does not match the running "
                "interpreter. Unset it to disable this optional pin, or run under "
                "the interpreter it names."
            )

    try:
        import transformers
    except ImportError as error:
        raise LoadError(
            "transformers is not importable, so no model can be loaded: " f"{error}"
        ) from error

    report["transformers"] = public_version(transformers.__version__)
    version = _version_tuple(transformers.__version__)
    if not version:
        report["warnings"].append(
            f"could not parse the transformers version {transformers.__version__!r}; "
            "the decoder-stack layout was not verified."
        )
    else:
        if version[0] != REQUIRED_TRANSFORMERS_MAJOR:
            raise LoadError(
                f"transformers {transformers.__version__} is major version "
                f"{version[0]}, and this harness requires major version "
                f"{REQUIRED_TRANSFORMERS_MAJOR}. The hooks resolve the decoder stack "
                "by module path against the 4.x layout; on another major version they "
                "attach to the wrong modules and the run returns a plausible wrong "
                "number instead of an error."
            )
        if version < MINIMUM_TRANSFORMERS:
            required = ".".join(str(part) for part in MINIMUM_TRANSFORMERS)
            raise LoadError(
                f"transformers {transformers.__version__} is older than the required "
                f"{required}. Earlier 4.x releases reject the ``dtype`` keyword the "
                "model loaders pass to from_pretrained, so loading would fail with a "
                "TypeError partway in rather than being refused here."
            )

    for name in HF_ENV_VARS:
        if os.environ.get(name) != "1":
            report["warnings"].append(
                f"{name} is not 1. Set it if this host's HuggingFace cache needs "
                "offline reads or cannot create symlinks."
            )

    import torch

    report["torch"] = public_version(torch.__version__)
    report["cuda_available"] = bool(torch.cuda.is_available())
    if not report["cuda_available"] and not allow_cpu:
        raise LoadError(
            "no CUDA device visible. Pass allow_cpu=True only for a shape check on a "
            "stub; a real battery on CPU is not a battery."
        )
    return report


def load(
    model_id: str = ANCHOR_MODEL_ID,
    dtype: str = "bfloat16",
    canvas: int = 448,
) -> Loaded:
    """Load the model and its processor onto cuda:0, and activate its family adapter.

    The family is resolved FROM THE MODEL ID, and an id no adapter claims raises
    rather than falling back to Qwen2-VL. Loading a LLaVA on the Qwen adapter would
    not crash: it would find zero ``<|image_pad|>`` runs, or, with a wrong pinned
    count, two runs of the wrong length, and the failure would surface as a strange
    number rather than as an error.

    The token count per image is DERIVED from the live processor here, immediately
    after pinning, and handed to the registry. ``spans.image_spans`` then asserts that
    derived number against the realised ``input_ids`` on every single encode, for
    every family. Nothing is assumed at any point.
    """
    import torch

    from . import models as families

    family = families.family_for_model_id(model_id)
    torch_dtype = {"bfloat16": torch.bfloat16, "float16": torch.float16,
                   "float32": torch.float32}[dtype]
    model, processor = family.load(model_id, torch_dtype)
    try:
        family.pin_processor(processor, canvas)
        tokens = int(family.tokens_per_image(processor))
    except families.FamilyError as error:
        raise LoadError(
            f"the {family.key} processor geometry could not be established, so the "
            f"image spans of this run would not be comparable: {error}"
        ) from error
    families.set_active(family, tokens_per_image=tokens)
    device = str(next(model.parameters()).device)
    return Loaded(
        model=model,
        processor=processor,
        model_id=model_id,
        dtype=dtype,
        is_anchor=(model_id == ANCHOR_MODEL_ID),
        device=device,
        family_key=family.key,
        tokens_per_image=tokens,
    )


def image_pad_id(processor: Any) -> int:
    """The image placeholder token id under the ACTIVE family.

    Named for Qwen2-VL's ``<|image_pad|>`` because that is what every call site in
    this package already calls it. The token itself is whatever the active adapter
    says, ``<image>`` on LLaVA 1.5.
    """
    from . import models as families

    try:
        return families.active().image_token_id(processor)
    except families.FamilyError as error:
        raise LoadError(str(error)) from error
