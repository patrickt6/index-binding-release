# Notice: the "seed-b" and "seed-c" sets are NOT independent samples

Added after an audit found this and before anyone relied on it.

`build_items` in `idxbind/stimuli.py` gives item `i` the seed `seed + i`, so that a set can be
extended in place. A consequence that was not noticed at the time is that two sets built with
seeds a few apart share almost all of their per item seeds, and the same per item seed produces the
identical scene: same shapes, same colours, same positions.

Measured overlap with the primary sets:

| set | shares with | overlap |
|---|---|---|
| `distinct-60-seed-b` | `distinct-60` | 59 of 60 items |
| `distinct-60-seed-c` | `distinct-60` | 58 of 60 items |
| `icb-40-seed-b` | `icb-40` | 38 of 40 items, 22 of 24 test items |

The item ids differ, because an id is `idx-<index>-<hash>` and the seed shift changes the index
prefix. Identical images therefore carry different ids, which is why every disjointness check that
compared ids passed. No test in this repository asserts cross set disjointness.

**What this does and does not affect.**

- **Not affected: the fit and test split inside any single set.** Seeds within one set are
  `seed + 0` to `seed + n - 1` and are all distinct. Every split was verified to have zero fit and
  test overlap. Within run validity stands.
- **Affected: any claim that these sets constitute independent samples or a replication.** Any such
  claim is withdrawn. Agreement between a primary set and its `seed-b` or `seed-c` neighbour is near
  duplication and carries no independent evidential weight.

A genuinely disjoint set was built later with seed 20261118, sharing zero items with any of
the above, and the effect does replicate on it.

**If you build a new set, increment the seed by at least `n`, and check the per item seed overlap
against every existing set before treating it as fresh.**
