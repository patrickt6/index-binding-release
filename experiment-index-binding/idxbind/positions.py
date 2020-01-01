"""Sub-span position schemes for the token position resolution test.

The exchange as run in Part B adds ``sign * alpha * delta`` to EVERY token of each
image span, 256 positions per span at the pinned 448 pixel canvas. That is an
intervention on a whole region, not a mechanism. This module builds the SUBSETS of
positions inside a span that let the same intervention be restricted, so the question
"which positions carry the effect" can be asked at all.

Nothing here touches ``hooks.py``. ``hooks.patch_directional`` already accepts any
``Sequence[Span]`` and slices ``tensor[0, span.start : span.stop, :]`` for each one,
and ``Span`` is a plain frozen start/stop dataclass, so a subset of positions is
expressed simply as several short spans instead of one long one. Verified by reading
``idxbind/hooks.py`` and ``idxbind/spans.py``.

THE CONTROL IS THE POINT. ``first-4`` perturbs four tokens where ``all`` perturbs
256, so it is a smaller total perturbation, and a lower flip rate would be expected
even if position did not matter at all. Every positional scheme is therefore paired
with ``random-k`` at the SAME k, drawn inside the same span. The comparison that can
support a localisation claim is scheme versus matched random, never scheme versus
``all``.

Budget accounting. Each patched token receives the same vector ``alpha * delta``, so
the total injected perturbation over a cell has Frobenius norm
``alpha * ||delta|| * sqrt(total patched tokens)``. ``injection_norm`` computes it, and
the driver records it on every row so a reviewer can see at a glance which conditions
are budget matched and which are not.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from .spans import Span

__all__ = [
    "SchemeError",
    "PositionPlan",
    "parse_scheme",
    "select_indices",
    "compress",
    "plan_for_span",
    "matched_random_name",
    "injection_norm",
    "DEFAULT_SCHEMES",
]

#: The pre-registered scheme list. Every one of these is reported, not just the best.
DEFAULT_SCHEMES: Tuple[str, ...] = (
    "all",
    "first-1", "first-4", "first-16", "first-64",
    "last-1", "last-4", "last-16", "last-64",
    "boundary-1", "boundary-4", "boundary-16", "boundary-64",
)

_KINDS = ("all", "first", "last", "boundary", "random")


class SchemeError(ValueError):
    """The position scheme string is not one this module implements."""


@dataclass(frozen=True)
class PositionPlan:
    """The realised sub spans for one image span under one scheme."""

    scheme: str
    kind: str
    n: int
    spans: Tuple[Span, ...]
    n_positions: int
    span_length: int
    clamped: bool

    def as_dict(self) -> Dict[str, object]:
        return {
            "scheme": self.scheme,
            "kind": self.kind,
            "n": self.n,
            "spans": [list(s.as_tuple()) for s in self.spans],
            "n_positions": self.n_positions,
            "span_length": self.span_length,
            "clamped": self.clamped,
        }


def parse_scheme(scheme: str) -> Tuple[str, int]:
    """``"first-16"`` becomes ``("first", 16)``. ``"all"`` becomes ``("all", 0)``."""
    text = str(scheme).strip().lower()
    if text == "all":
        return ("all", 0)
    if "-" not in text:
        raise SchemeError(
            f"unknown scheme {scheme!r}. Expected 'all' or one of "
            f"{[k for k in _KINDS if k != 'all']} followed by '-N', for example 'first-16'."
        )
    kind, _, tail = text.partition("-")
    if kind not in _KINDS or kind == "all":
        raise SchemeError(f"unknown scheme kind {kind!r} in {scheme!r}; known kinds are {_KINDS}")
    try:
        n = int(tail)
    except ValueError as error:
        raise SchemeError(f"scheme {scheme!r} has a non-integer count {tail!r}") from error
    if n <= 0:
        raise SchemeError(f"scheme {scheme!r} asks for {n} positions, which is not an intervention")
    return (kind, n)


def select_indices(kind: str, n: int, length: int, seed: int) -> List[int]:
    """The positions inside a span of ``length`` tokens, as offsets from its start.

    Clamping is explicit and is recorded by the caller. ``first-64`` on a span of 16
    tokens is ``all`` and must be labelled as such, because silently reporting it as a
    64 position result would be a fabricated number.
    """
    if length <= 0:
        raise SchemeError("cannot select positions inside an empty span")
    if kind == "all":
        return list(range(length))
    if kind == "first":
        return list(range(min(n, length)))  # MUT
    if kind == "last":
        k = min(n, length)
        return list(range(length - k, length))
    if kind == "boundary":
        if 2 * n >= length:
            return list(range(length))
        return list(range(n)) + list(range(length - n, length))
    if kind == "random":
        k = min(n, length)
        return sorted(random.Random(int(seed)).sample(range(length), k))
    raise SchemeError(f"unknown kind {kind!r}")


def compress(offsets: Sequence[int], start: int) -> List[Span]:
    """Turn sorted offsets into the fewest half-open ``Span`` objects covering them.

    A scattered random subset becomes many one token spans, which ``patch_directional``
    handles because it simply iterates the sequence it is given. Compression only
    exists so that the contiguous schemes stay cheap and readable in the artifact.
    """
    ordered = sorted(int(o) for o in offsets)
    if not ordered:
        raise SchemeError("an empty position set is a no-op, not an intervention")
    if len(set(ordered)) != len(ordered):
        raise SchemeError("duplicate positions requested")
    out: List[Span] = []
    run_start = previous = ordered[0]
    for offset in ordered[1:]:
        if offset == previous + 1:
            previous = offset
            continue
        out.append(Span(start + run_start, start + previous + 1))
        run_start = previous = offset
    out.append(Span(start + run_start, start + previous + 1))
    return out


def plan_for_span(scheme: str, span: Span, seed: int) -> PositionPlan:
    """The realised sub spans for one scheme applied to one image span."""
    kind, n = parse_scheme(scheme)
    length = len(span)
    offsets = select_indices(kind, n, length, seed)
    spans = compress(offsets, span.start)
    covered = sum(len(s) for s in spans)
    if covered != len(offsets):
        raise SchemeError("compression lost positions; refusing to patch a wrong set")
    clamped = kind != "all" and covered >= length
    return PositionPlan(
        scheme=scheme,
        kind=kind,
        n=n,
        spans=tuple(spans),
        n_positions=covered,
        span_length=length,
        clamped=bool(clamped),
    )


def matched_random_name(n_positions: int) -> str:
    """The name of the size matched random control for a scheme of this size."""
    return f"random-{int(n_positions)}"


def injection_norm(delta_norm: float, alpha: float, n_tokens_total: int) -> float:
    """Frobenius norm of the whole perturbation actually added to the residual stream.

    Every patched token gets the same vector ``alpha * delta`` up to sign, and sign does
    not change a norm, so the total is ``alpha * ||delta|| * sqrt(count)``.
    """
    return float(abs(float(alpha)) * float(delta_norm) * math.sqrt(int(n_tokens_total)))
