"""Path setup, and the rule that no test may leak an active family into another.

The registry holds one module-level active family. A test that activates LLaVA and
does not put it back would make every later test render LLaVA prompts, and the Qwen
regression fixtures would then fail for a reason that has nothing to do with the code
under test. The autouse fixture resets before AND after every test.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FIXTURES = Path(__file__).resolve().parent / "fixtures"
LLAVA_MODEL_ID = "llava-hf/llava-1.5-7b-hf"
LLAVA_OV_MODEL_ID = "llava-hf/llava-onevision-qwen2-7b-ov-hf"
SMOLVLM2_MODEL_ID = "HuggingFaceTB/SmolVLM2-2.2B-Instruct"
IDEFICS3_MODEL_ID = "HuggingFaceM4/Idefics3-8B-Llama3"


@pytest.fixture(autouse=True)
def _reset_family():
    from idxbind import models as families

    families.reset_active()
    yield
    families.reset_active()


@pytest.fixture(scope="session")
def llava_processor():
    """The real LLaVA processor. NO WEIGHTS ARE LOADED and no card is touched.

    Skips loudly if the model is not cached locally, so the suite still runs on a
    machine that has never downloaded it.
    """
    import os

    try:
        from transformers import AutoProcessor

        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        return AutoProcessor.from_pretrained(LLAVA_MODEL_ID)
    except Exception as error:  # pragma: no cover - environment dependent
        pytest.skip(
            f"the {LLAVA_MODEL_ID} processor is not available here "
            f"({type(error).__name__}: {error}), so the checks that need the real "
            "tokeniser and image processor cannot run. They DO run wherever the "
            "model is cached, and that is where the run-time assertion lives."
        )


@pytest.fixture(scope="session")
def _smolvlm2_processor_raw():
    """The real SmolVLM2 processor, loaded once. NO WEIGHTS ARE LOADED.

    Only the config, tokeniser and processor JSON of that repository are read; the
    safetensors are never touched. Skips loudly if they are not cached on this box.
    """
    import os

    try:
        from transformers import AutoProcessor

        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        return AutoProcessor.from_pretrained(SMOLVLM2_MODEL_ID)
    except Exception as error:  # pragma: no cover - environment dependent
        pytest.skip(
            f"the {SMOLVLM2_MODEL_ID} processor is not available on this box "
            f"({type(error).__name__}: {error}), so the checks that need the real "
            "tokeniser and image processor cannot run here. They DO run on the box "
            "the battery runs on, and that is where the run-time assertion lives."
        )


@pytest.fixture()
def smolvlm2_processor(_smolvlm2_processor_raw):
    """The SmolVLM2 processor with its TILING FLAG RESTORED TO THE SHIPPED DEFAULT.

    This wrapper is not cosmetic. ``SmolVLM2Family.pin_processor`` mutates the shared
    processor object by setting ``do_image_splitting = False``, and a session-scoped
    processor would carry that mutation into every later test. The tests that assert
    what the SHIPPED default does, which is the trap this port is about, would then
    silently pass for the wrong reason. Reset before and after, every test.
    """
    processor = _smolvlm2_processor_raw
    image_processor = getattr(processor, "image_processor", None)
    shipped = True
    if image_processor is not None:
        image_processor.do_image_splitting = shipped
    yield processor
    if image_processor is not None:
        image_processor.do_image_splitting = shipped


@pytest.fixture(scope="session")
def _idefics3_processor_raw():
    """The real Idefics3 processor, loaded once. NO WEIGHTS ARE LOADED."""
    import os

    try:
        from transformers import AutoProcessor

        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        return AutoProcessor.from_pretrained(IDEFICS3_MODEL_ID)
    except Exception as error:  # pragma: no cover - environment dependent
        pytest.skip(
            f"the {IDEFICS3_MODEL_ID} processor is not available on this box "
            f"({type(error).__name__}: {error}), so the checks that need the real "
            "tokeniser and image processor cannot run here. They DO run on the box "
            "the battery runs on, and that is where the run-time assertion lives."
        )


@pytest.fixture()
def idefics3_processor(_idefics3_processor_raw):
    """Idefics3 with its TILING FLAG RESTORED TO THE SHIPPED DEFAULT, every test.

    Same reason as ``smolvlm2_processor``: ``pin_processor`` mutates the shared object,
    and a session-scoped processor would carry that mutation forward, so the tests that
    assert what the SHIPPED default does would pass for the wrong reason.
    """
    processor = _idefics3_processor_raw
    image_processor = getattr(processor, "image_processor", None)
    if image_processor is not None:
        image_processor.do_image_splitting = True
    yield processor
    if image_processor is not None:
        image_processor.do_image_splitting = True


@pytest.fixture(scope="session")
def llava_ov_processor():
    """The real LLaVA-OneVision processor. NO WEIGHTS ARE LOADED.

    Same contract as ``llava_processor``: the processor and tokeniser files of that
    repository are a few megabytes and carry no parameters, and the four safetensors
    shards are never touched. Skips loudly if they are not cached on this box.
    """
    import os

    try:
        from transformers import AutoProcessor

        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        return AutoProcessor.from_pretrained(LLAVA_OV_MODEL_ID)
    except Exception as error:  # pragma: no cover - environment dependent
        pytest.skip(
            f"the {LLAVA_OV_MODEL_ID} processor is not available on this box "
            f"({type(error).__name__}: {error}), so the checks that need the real "
            "tokeniser and image processor cannot run here. They DO run on the box "
            "the battery runs on, and that is where the run-time assertion lives."
        )
