"""Artifact writing: a provenance envelope wrapped around a hashed payload.

No writer outside this package is imported, so an independent reimplementation stays
independent of the harness it is compared against. The DOCUMENT SHAPE is fixed, so that
a reader, and any downstream checker, sees the same three keys: ``provenance``,
``payload``, ``payload_hash``.

Rules enforced here rather than remembered:

* ``human_signed`` is written as False on every payload and this module refuses to
  write True. Only a human changes that, and an agent performing a screen is not a
  signature.
* the payload hash is over canonical JSON of the payload alone, so reformatting the
  file does not break verification but editing a number does.
* writes are atomic, so a crashed run leaves the previous artifact or nothing.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Union

SCHEMA_VERSION = "idxbind-artifact-1"

__all__ = [
    "ArtifactIntegrityError",
    "SCHEMA_VERSION",
    "canonicalise",
    "content_hash",
    "legacy_content_hash",
    "write_artifact",
    "load_artifact",
    "library_versions",
    "hardware_fingerprint",
    "public_version",
    "public_path",
    "public_config",
    "invocation",
]


class ArtifactIntegrityError(RuntimeError):
    """The artifact on disk does not hash to its stored payload hash."""


def _json_key(key: Any) -> str:
    """Coerce a dict key exactly the way ``json.dumps`` coerces it.

    JSON has no key type but string, so ``json.dumps`` rewrites int, float, bool and
    None keys into strings on the way out and ``json.loads`` hands them back as
    strings. Hashing must happen in that same key space or a file will fail to verify
    purely because it has been through JSON once. Note that ``default=`` is NOT
    consulted for keys, so a key of any other type is a TypeError here just as it is
    inside ``json.dumps``.
    """
    if isinstance(key, str):
        return key
    if isinstance(key, bool):
        return "true" if key else "false"
    if isinstance(key, int):
        return int.__repr__(key)
    if isinstance(key, float):
        if key != key:
            return "NaN"
        if key == float("inf"):
            return "Infinity"
        if key == float("-inf"):
            return "-Infinity"
        return float.__repr__(key)
    if key is None:
        return "null"
    raise TypeError(f"keys must be str, int, float, bool or None, not {type(key).__name__}")


def canonicalise(obj: Any) -> Any:
    """Return ``obj`` reduced to the exact value space a JSON round trip produces.

    Every asymmetry between a live Python payload and the same payload read back off
    disk is collapsed here, so that
    ``content_hash(x) == content_hash(json.loads(json.dumps(x, default=repr)))``:

    * dict keys are coerced to strings (the bug this exists for: integer layer keys
      sort 0, 2, 10 in memory and "0", "10", "2" on re-read);
    * tuples become lists, because JSON has only arrays;
    * anything else that JSON cannot carry becomes ``repr`` of itself, matching the
      ``default=repr`` the encoder is given, so sets and numpy scalars and Paths land
      on the same string in memory as on disk.
    """
    if isinstance(obj, str) or obj is None or isinstance(obj, bool):
        return obj
    if isinstance(obj, (int, float)):
        return obj
    if isinstance(obj, dict):
        return {_json_key(k): canonicalise(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [canonicalise(v) for v in obj]
    return repr(obj)


def _canonical_json(obj: Any) -> str:
    return json.dumps(
        canonicalise(obj), sort_keys=True, separators=(",", ":"), default=repr
    )


def content_hash(obj: Any) -> str:
    return hashlib.sha256(_canonical_json(obj).encode("utf-8")).hexdigest()


def legacy_content_hash(obj: Any) -> str:
    """The pre-fix hashing rule, kept only so ``restamp.py`` can verify old files.

    Never use this to write. It is the rule that hashed integer keys in numeric order
    while JSON wrote them in string order, so it disagrees with itself across a round
    trip. It is here purely so that an artifact written under it can be proved intact
    BEFORE its hash is rewritten under the new rule.
    """
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), default=repr).encode(
            "utf-8"
        )
    ).hexdigest()


def _git(args, cwd: Path) -> Optional[str]:
    try:
        out = subprocess.run(
            ["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=20
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip()


def git_state(repo_dir: Optional[Union[str, os.PathLike]] = None) -> Dict[str, Any]:
    cwd = Path(repo_dir) if repo_dir is not None else Path(__file__).resolve().parent
    commit = _git(["rev-parse", "HEAD"], cwd)
    status = _git(["status", "--porcelain"], cwd)
    return {
        "commit": commit,
        "dirty": None if status is None else bool(status.strip()),
    }


def public_version(version: Optional[str]) -> Optional[str]:
    """Drop a PEP 440 local version label, so ``1.2.3+localtag`` becomes ``1.2.3``.

    The part after ``+`` is a build tag. It names the accelerator toolkit the wheel was
    compiled against, which implies a hardware class, and it is not needed to reproduce
    a result. The public version is the reproducibility information and is kept.
    """
    if version is None:
        return None
    return str(version).split("+", 1)[0]


def library_versions() -> Dict[str, Optional[str]]:
    out: Dict[str, Optional[str]] = {"python": sys.version.split()[0]}
    for name in ("torch", "transformers", "numpy", "PIL"):
        try:
            module = __import__(name)
        except Exception:
            out[name] = None
            continue
        out[name] = public_version(getattr(module, "__version__", None))
    return out


def hardware_fingerprint() -> Dict[str, Any]:
    """The run's CAPABILITIES, deliberately not its identity.

    Records the operating system family and whether a CUDA device was visible, because
    those are what a reader needs in order to judge whether a number is comparable.

    It does NOT record the interpreter path, the full platform string or the device
    model name. Each of those identifies a particular machine or its owner, none of
    them is needed to reproduce a result, and this envelope is written into every
    artifact, including artifacts a user may pass on to someone else.
    """
    info: Dict[str, Any] = {
        "os": platform.system(),
        "cuda_available": None,
    }
    try:
        import torch

        info["cuda_available"] = bool(torch.cuda.is_available())
    except Exception:
        pass
    return info


def _bundle_root() -> Path:
    """The directory the shipped packages sit in, used to relativise recorded paths."""
    return Path(__file__).resolve().parent.parent.parent


REDACTED = "[redacted for release]"

_DATA_SUFFIXES = frozenset(
    {
        ".json", ".jsonl", ".pt", ".pth", ".png", ".jpg", ".jpeg", ".txt", ".csv",
        ".tsv", ".npz", ".npy", ".safetensors", ".md", ".yaml", ".yml", ".pkl",
        ".bin", ".log", ".ini", ".cfg", ".toml", ".pdf", ".svg", ".zip", ".gz",
    }
)


def _looks_like_path(value: str) -> bool:
    """Whether a recorded value should be treated as a path rather than a plain label.

    Deliberately broad: anything with a separator, a home reference, an environment
    reference, or a data-file suffix is treated as a path, because a value that is
    wrongly treated as a path is only redacted, whereas a path that is wrongly treated
    as a label is recorded verbatim. A bare file name counts, since a file name alone
    can identify a person.
    """
    if not value or value == REDACTED:
        return False
    if "/" in value or "\\" in value:
        return True
    if value.startswith("~"):
        return True
    if "%" in value or "$" in value:
        return True
    try:
        return Path(value).suffix.lower() in _DATA_SUFFIXES
    except (TypeError, ValueError):
        return False


def public_path(value: str) -> str:
    """Reduce one recorded path so it cannot carry a home directory or a user name.

    A value that does not look like a path is returned unchanged, so plain labels such
    as ``index`` or ``logit_diff`` survive.

    A path is first expanded, so that ``~``, ``%USERPROFILE%`` and ``$HOME`` cannot slip
    through by not being absolute, and then resolved, which also collapses any parent
    traversal. It is recorded RELATIVE TO THE BUNDLE ROOT only when it resolves inside
    the bundle AND exists there, which keeps enough structure for a consumer to open it.

    Anything else becomes a fixed redaction literal: a path outside the bundle, a path
    that cannot be resolved, and a name that merely looks like a bundle file but is not
    one. It is never recorded as a partial path and never as its bare last component,
    because the last component of a home directory is the user name and the last
    component of a file can be a person's name.
    """
    if not isinstance(value, str) or not _looks_like_path(value):
        return value
    try:
        expanded = os.path.expandvars(os.path.expanduser(value))
    except Exception:
        return REDACTED
    try:
        resolved = Path(expanded).resolve()
        relative = resolved.relative_to(_bundle_root())
        if not resolved.exists():
            return REDACTED
    except (OSError, ValueError):
        return REDACTED
    return relative.as_posix()


def public_config(node: Any) -> Any:
    """Copy a recorded config with every absolute path reduced by ``public_path``.

    Applied to the provenance config because drivers pass their parsed arguments
    straight in, so any path-valued option lands in the artifact verbatim. Walks nested
    dicts and lists; leaves non-string leaves alone.
    """
    if isinstance(node, str):
        return public_path(node)
    if isinstance(node, dict):
        return {key: public_config(value) for key, value in node.items()}
    if isinstance(node, (list, tuple)):
        return [public_config(value) for value in node]
    return node


def invocation(argv: Optional[Sequence[str]] = None) -> List[str]:
    """The command line, rewritten so it cannot carry a home directory or a user name.

    The first token is reduced to the script's bare file name, since it is usually the
    interpreter's view of the script and is frequently absolute. Every later token is
    passed through ``public_path``.
    """
    tokens = list(sys.argv if argv is None else argv)
    if not tokens:
        return []
    return [Path(tokens[0]).name] + [public_path(token) for token in tokens[1:]]


def build_envelope(
    config: Mapping[str, Any],
    seeds: Optional[Mapping[str, Any]] = None,
    extra: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    envelope: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "written_utc": datetime.now(timezone.utc).isoformat(),
        "git": {
            "recorded": False,
            "reason": "omitted by design, so an artifact cannot be tied to a checkout",
        },
        "hardware": hardware_fingerprint(),
        "libraries": library_versions(),
        "config": public_config(dict(config)),
        "seeds": dict(seeds or {}),
        "argv": invocation(),
    }
    if extra:
        envelope["extra"] = dict(extra)
    return envelope


def write_artifact(
    path: Union[str, os.PathLike],
    payload: Dict[str, Any],
    config: Mapping[str, Any],
    seeds: Optional[Mapping[str, Any]] = None,
    extra: Optional[Mapping[str, Any]] = None,
) -> Path:
    """Write ``payload`` inside a provenance envelope, atomically.

    ``human_signed`` is forced to False. Passing True raises, because the only way a
    True gets onto an artifact is a human editing it by hand.
    """
    if payload.get("human_signed") is True:
        raise ValueError(
            "human_signed True was passed to write_artifact. No script signs "
            "anything here; a human reads the output and signs."
        )
    payload = dict(payload)
    payload["human_signed"] = False
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    document = {
        "provenance": build_envelope(config, seeds=seeds, extra=extra),
        "payload": payload,
        "payload_hash": content_hash(payload),
    }
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_text(
        json.dumps(document, indent=2, sort_keys=True, default=repr), encoding="utf-8"
    )
    os.replace(tmp, target)
    return target


def load_artifact(path: Union[str, os.PathLike], verify: bool = True) -> Dict[str, Any]:
    target = Path(path)
    document = json.loads(target.read_text(encoding="utf-8"))
    if "payload" not in document or "payload_hash" not in document:
        raise ArtifactIntegrityError(f"{target} is not an idxbind artifact")
    if verify:
        recomputed = content_hash(document["payload"])
        if recomputed != document["payload_hash"]:
            raise ArtifactIntegrityError(
                f"{target} payload hash mismatch: stored {document['payload_hash']}, "
                f"recomputed {recomputed}. No number in it may be reported."
            )
    return document
