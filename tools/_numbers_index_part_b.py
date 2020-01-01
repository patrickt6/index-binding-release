# loads-partB.py
# Re-runnable provenance loader for main.tex lines 234-560 (Part B).
# Run:  python loads-partB.py
# CPU only. No model is loaded.
import os, sys, json, collections

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

REL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REL, "experiment-index-binding"))
from idxbind.artifacts import load_artifact   # hash-verifies on load


def P(*p):
    return os.path.join(REL, *p)


def say(label, value):
    print(f"{label}: {value}")


def banked(name):
    with open(P("experiment-index-binding", "out", "banked-reads", name), encoding="utf-8") as f:
        return json.load(f)


def payload(*p):
    return load_artifact(P(*p))["payload"]


print("=" * 78)
print("BLOCK 1 -- collapse-ladder control run (g7 fitted+C4, g8 all three variants)")
print("=" * 78)

CELLS = [("A_identity", 27), ("A_identity", 29), ("A_identity", 31),
         ("B1", 27), ("B1", 29), ("B1", 31)]

g8 = {}
for arm, L in CELLS:
    g8[(arm, L)] = payload("experiment-index-binding", "out", "g8-cosmatched-collapse",
                           f"{arm}-L{L}", "contrastive.json")


def rows_stats(rows):
    n = len(rows)
    share = max(collections.Counter(r["chosen"] for r in rows).values()) / n
    acc = sum(1 for r in rows if r["chosen"] == r["gt_label"]) / n
    mass = sum(r["on_label_mass"] for r in rows) / n
    return n, share, acc, mass


pl = g8[("A_identity", 29)]
say("g8 A_identity-L29 payload.alphas count", len(pl["alphas"]))
say("g8 A_identity-L29 payload.layers", pl["layers"])
k0 = [k for k in pl["causal"]["conditions"] if k.split("|")[1] == "real"][0]
say("g8 rows per condition", len(pl["causal"]["conditions"][k0]["rows"]))
say("g8 distinct item_ids per condition",
    len({r["item_id"] for r in pl["causal"]["conditions"][k0]["rows"]}))
say("g8 distinct legend_ids per condition",
    sorted({r["legend_id"] for r in pl["causal"]["conditions"][k0]["rows"]}))
say("g8 variants present", sorted({k.split("|")[1] for k in pl["causal"]["conditions"]}))


def realised_doses(arm, L):
    p = g8[(arm, L)]
    norm = p["geometry"]["norms"][arm][str(L)]
    return sorted({round(abs(a) * norm, 3) for a in p["alphas"] if a != 0.0})


say("g8 realised |alpha|*||d|| ladder, A_identity L29", realised_doses("A_identity", 29))
say("g8 realised |alpha|*||d|| ladder, B1 L31", realised_doses("B1", 31))

GATE2 = 0.85
summary = {}
for variant in ("real", "C4_random", "C6_cosmatched"):
    n_cond = 0
    gate2_hits = 0
    departs = 0
    min_row_mass = 1.0
    min_cell_mass = 1.0
    shares = set()
    accs = set()
    percell = {}
    for arm, L in CELLS:
        p = g8[(arm, L)]
        hits = 0
        for k, cond in p["causal"]["conditions"].items():
            _a, v, _lay, al = k.split("|")
            if v != variant:
                continue
            alpha = float(al[1:])
            if alpha == 0.0:
                continue
            n_cond += 1
            n, share, acc, mass = rows_stats(cond["rows"])
            min_cell_mass = min(min_cell_mass, mass)
            min_row_mass = min(min_row_mass, min(r["on_label_mass"] for r in cond["rows"]))
            shares.add(round(share, 4))
            accs.add(round(acc, 4))
            if share >= GATE2:
                gate2_hits += 1
                hits += 1
            if abs(share - 0.5) > 1e-12:
                departs += 1
        percell[(arm, L)] = hits
    summary[variant] = dict(n_cond=n_cond, gate2=gate2_hits, departs=departs,
                            percell=percell, min_cell_mass=min_cell_mass,
                            min_row_mass=min_row_mass, shares=sorted(shares),
                            accs=sorted(accs))
    say(f"[{variant}] non-zero-dose conditions", n_cond)
    say(f"[{variant}] conditions reaching constant-answer gate (letter_share>={GATE2})", gate2_hits)
    say(f"[{variant}] conditions departing from letter share 0.5000", departs)
    say(f"[{variant}] per-cell gate counts",
        {f"{a}-L{l}": v for (a, l), v in percell.items()})
    if variant == "C4_random":
        say("[C4_random] distinct letter shares observed", summary[variant]["shares"])
        say("[C4_random] distinct accuracies observed", summary[variant]["accs"])

say("per-cell gate-count difference real vs C6 (max abs)",
    max(abs(summary["real"]["percell"][c] - summary["C6_cosmatched"]["percell"][c]) for c in CELLS))
say("min per-CONDITION mean on-label mass, non-zero doses, all variants",
    min(summary[v]["min_cell_mass"] for v in summary))
say("min SINGLE-ROW on-label mass, non-zero doses, all variants",
    min(summary[v]["min_row_mass"] for v in summary))

allrow = []
allcell = []
for arm, L in CELLS:
    for k, cond in g8[(arm, L)]["causal"]["conditions"].items():
        n, share, acc, mass = rows_stats(cond["rows"])
        allcell.append(mass)
        allrow.extend(r["on_label_mass"] for r in cond["rows"])
say("min per-CONDITION mean on-label mass incl alpha=0", min(allcell))
say("min SINGLE-ROW on-label mass incl alpha=0", min(allrow))


def onset(arm, L, variant, sign):
    p = g8[(arm, L)]
    norm = p["geometry"]["norms"][arm][str(L)]
    best = None
    for k, cond in p["causal"]["conditions"].items():
        _a, v, _lay, al = k.split("|")
        if v != variant:
            continue
        alpha = float(al[1:])
        if alpha == 0.0 or (alpha > 0) != (sign > 0):
            continue
        n, share, acc, mass = rows_stats(cond["rows"])
        if share >= GATE2:
            d = round(abs(alpha) * norm, 1)
            best = d if best is None else min(best, d)
    return best


print("-- onset dose (lowest rung reaching the constant-answer gate) --")
same = 0
diffs = []
for arm, L in CELLS:
    for sign, sname in ((1, "positive"), (-1, "negative")):
        r_on = onset(arm, L, "real", sign)
        c_on = onset(arm, L, "C6_cosmatched", sign)
        print(f"   {arm} L{L} {sname}: real={r_on}  C6={c_on}")
        if r_on == c_on:
            same += 1
        else:
            diffs.append((arm, L, sname, r_on, c_on))
say("sign-by-layer comparisons with identical onset (of 12)", same)
say("comparisons that differ (arm, layer, sign, real, C6)", diffs)

print("-- ||d|| per cell (C6 is norm preserving by construction) --")
for arm, L in CELLS:
    say(f"   ||d|| {arm} L{L}", g8[(arm, L)]["geometry"]["norms"][arm][str(L)])

print("-- g7 vs g8 bit-for-bit reproduction of real + C4 conditions --")
n_match = 0
n_total = 0
mismatched = []
for arm, L in CELLS:
    p7 = payload("experiment-index-binding", "out", "g7", f"{arm}-L{L}", "contrastive.json")
    c7 = p7["causal"]["conditions"]
    c8 = g8[(arm, L)]["causal"]["conditions"]
    for k, cond in c7.items():
        if k.split("|")[1] not in ("real", "C4_random"):
            continue
        n_total += 1
        if k in c8 and json.dumps(c8[k]["rows"], sort_keys=True) == json.dumps(cond["rows"], sort_keys=True):
            n_match += 1
        else:
            mismatched.append(k)
say("g7 real+C4 conditions matched bit for bit in g8", f"{n_match} of {n_total}")
if mismatched:
    say("mismatched keys (first 5)", mismatched[:5])

print()
print("=" * 78)
print("BLOCK 2 -- C6 cosine bank")
print("=" * 78)
cb = json.load(open(P("experiment-index-binding", "out", "c6-cosine-bank", "c6_cosines.json"),
                    encoding="utf-8"))
say("c6_cosines.json hidden_size", cb["hidden_size"])
say("c6_cosines.json n_draws", cb["n_draws"])
for L in ("L27", "L29", "L31"):
    e = cb["layers"][L]
    say(f"{L} target_cos_direction_to_reference", e["target_cos_direction_to_reference"])
    say(f"{L} mean cos(control, arm) over 20 draws", e["mean"])

print()
print("=" * 78)
print("BLOCK 3 -- direction geometry (cosines, norms) from g8 payload.geometry")
print("=" * 78)
for L in (27, 29, 31):
    g = g8[("A_identity", L)]["geometry"]
    say(f"L{L} cos(A_identity, A_letter)  [cosines.armAletter_vs_armA]",
        g["cosines"]["armAletter_vs_armA"][str(L)])
    say(f"L{L} cos(A_identity, B1)        [cosines.armA_vs_armB1]",
        g["cosines"]["armA_vs_armB1"][str(L)])
    say(f"L{L} cos(A_identity, C1_object) [cosines.armA_vs_armC1]",
        g["cosines"]["armA_vs_armC1"][str(L)])
    say(f"L{L} cos(A_identity, B2)        [cosines.armA_vs_armB2]",
        g["cosines"]["armA_vs_armB2"][str(L)])
    say(f"L{L} ||A_identity|| [geometry.norms.A_identity]", g["norms"]["A_identity"][str(L)])
    say(f"L{L} ||B2||        [geometry.norms.B2]", g["norms"]["B2"][str(L)])
    say(f"L{L} ratio ||A_identity||/||B2||",
        g["norms"]["A_identity"][str(L)] / g["norms"]["B2"][str(L)])


print()
print("=" * 78)
print("BLOCK 4 -- transfer checks / tab:bridge (Set A = g4c on collaborator-colour-60,")
print("           Set B = g8 B1 cells on distinct-60), colour arm B1")
print("=" * 78)


def onset_pair(p, arm, L, variant):
    norm = p["geometry"]["norms"][arm][str(L)]
    out = {}
    for sign, sname in ((1, "positive"), (-1, "negative")):
        best = None
        for k, cond in p["causal"]["conditions"].items():
            _a, v, _l, al = k.split("|")
            if v != variant:
                continue
            a = float(al[1:])
            if a == 0.0 or (a > 0) != (sign > 0):
                continue
            n, share, acc, mass = rows_stats(cond["rows"])
            if share >= GATE2:
                d = round(abs(a) * norm, 1)
                best = d if best is None else min(best, d)
        out[sname] = best
    return out


setA = {}
setB = {}
depA = depB = totA = totB = 0
for L in (27, 29, 31):
    pa = payload("experiment-index-binding", "out", "g4c", f"B1-L{L}", "contrastive.json")
    pb = g8[("B1", L)]
    setA[L] = onset_pair(pa, "B1", L, "real")
    setB[L] = onset_pair(pb, "B1", L, "real")
    for p, which in ((pa, "A"), (pb, "B")):
        for k, cond in p["causal"]["conditions"].items():
            if k.split("|")[1] != "C4_random":
                continue
            n, share, acc, mass = rows_stats(cond["rows"])
            if which == "A":
                totA += 1
                depA += 1 if abs(share - 0.5) > 1e-12 else 0
            else:
                totB += 1
                depB += 1 if abs(share - 0.5) > 1e-12 else 0
    say(f"L{L} onset  SetA(g4c)", setA[L])
    say(f"L{L} onset  SetB(g8 B1)", setB[L])
say("Set A matched-random conditions departing from 0.5000", f"{depA} of {totA}")
say("Set B matched-random conditions departing from 0.5000", f"{depB} of {totB}")

pa = payload("experiment-index-binding", "out", "g4c", "B1-L29", "contrastive.json")
pb = g8[("B1", 29)]
sa = set(pa["split"]["fit"]) | set(pa["split"]["test"])
sb = set(pb["split"]["fit"]) | set(pb["split"]["test"])
say("Set A item count", len(sa))
say("Set B item count", len(sb))
say("Set A and Set B intersection size", len(sa & sb))
say("Set A stimulus dir (provenance.argv)",
    load_artifact(P("experiment-index-binding", "out", "g4c", "B1-L29",
                    "contrastive.json"))["provenance"]["argv"][1:3])
say("Set B stimulus dir (provenance.argv)",
    load_artifact(P("experiment-index-binding", "out", "g8-cosmatched-collapse", "B1-L29",
                    "contrastive.json"))["provenance"]["argv"][1:3])
say("g8 run seed (provenance.config.seed)",
    load_artifact(P("experiment-index-binding", "out", "g8-cosmatched-collapse", "B1-L29",
                    "contrastive.json"))["provenance"]["config"]["seed"])
k0 = [k for k in pb["causal"]["conditions"] if k.split("|")[1] == "real"][0]
say("g8 row multiplicity: presentation-order breakdown",
    collections.Counter(tuple(r["order"]) for r in pb["causal"]["conditions"][k0]["rows"]))
say("g8 legend_ids present in rows",
    sorted({r["legend_id"] for r in pb["causal"]["conditions"][k0]["rows"]}))
say("g8 label tuples present in rows",
    sorted({tuple(r["labels"]) for r in pb["causal"]["conditions"][k0]["rows"]}))

print()
print("=" * 78)
print("BLOCK 5 -- Idefics3-8B-Llama3 (g3b)")
print("=" * 78)
for dname in ("idefics3-Aid", "idefics3-Asw"):
    p = payload("experiment-index-binding", "out", "g3b", dname, "contrastive.json")
    say(f"{dname} payload.layers", p["layers"])
    c4max = realmax = 0.0
    zero = None
    for k, cond in p["causal"]["conditions"].items():
        _a, v, _l, al = k.split("|")
        a = float(al[1:])
        n, share, acc, mass = rows_stats(cond["rows"])
        if v == "C4_random":
            c4max = max(c4max, share)
        if v == "real":
            realmax = max(realmax, share)
            if a == 0.0:
                zero = (share, acc, mass)
    say(f"{dname} max C4_random letter share", c4max)
    say(f"{dname} max fitted letter share", realmax)
    say(f"{dname} alpha=0 (letter_share, accuracy, mean on_label_mass)", zero)

print()
print("=" * 78)
print("BLOCK 6 -- sub-saturation ladder g1 (fitted arms)")
print("=" * 78)
G1 = ["Aid-L29", "Aid-L31", "Asw-L27", "Asw-L29", "Asw-L31",
      "B1-L27", "B1-L29", "B1-L31", "B2-L27", "B2-L29", "B2-L31"]
tot = dep = gate = 0
mx = 0.0
for c in G1:
    p = payload("experiment-index-binding", "out", "g1", c, "contrastive.json")
    for k, cond in p["causal"]["conditions"].items():
        n, share, acc, mass = rows_stats(cond["rows"])
        mx = max(mx, share)
        if k.split("|")[1] != "real":
            continue
        tot += 1
        if abs(share - 0.5) > 1e-12:
            dep += 1
        if share >= GATE2:
            gate += 1
say("g1 fitted (real) conditions total", tot)
say("g1 fitted conditions departing from letter share 0.5000", dep)
say("g1 fitted conditions reaching the constant-answer gate", gate)
say("g1 max letter share anywhere, all variants", mx)

print()
print("=" * 78)
print("BLOCK 7 -- projection null (experiment-readout/out/necessity-main/necessity.json)")
print("=" * 78)
nec = json.load(open(P("experiment-readout", "out", "necessity-main", "necessity.json"),
                     encoding="utf-8"))["payload"]
say("payload.n_rows", nec["n_rows"])
say("payload.layers", nec["layers"])
nrows = nec["rows"]
say("min clean_margin over all rows", min(r["clean_margin"] for r in nrows))
say("rows whose answer changed (clean_label != patched_label)",
    sum(1 for r in nrows if r["clean_label"] != r["patched_label"]))
for L in (10, 12, 14):
    for cond in ("remove_delta", "remove_random"):
        v = [r for r in nrows if r["layer"] == L and r["condition"] == cond]
        costs = [r["clean_margin"] - r["patched_margin"] for r in v]
        say(f"L{L} {cond}: mean margin cost", sum(costs) / len(costs))
        say(f"L{L} {cond}: max single-row margin cost", max(costs))

print()
print("=" * 78)
print("BLOCK 8 -- legend-swap protocol shape (analysis/legend/legend.json)")
print("=" * 78)
lg = json.load(open(P("experiment-index-binding", "out", "analysis", "legend", "legend.json"),
                    encoding="utf-8"))
for run in ("legend-dose-identity", "legend-dose-swapped"):
    rv = lg["runs"][run]
    per = collections.Counter()
    for k, v in rv["cells"].items():
        per[k.split("|")[2]] += v["n"]
    say(f"{run} layers", sorted({k.split('|')[0] for k in rv['cells']}))
    say(f"{run} alphas", sorted({k.split('|')[1] for k in rv['cells']}))
    say(f"{run} arms", sorted({k.split('|')[2] for k in rv['cells']}))
    say(f"{run} n_cells (arms x cells)", rv["n_cells"])
    say(f"{run} n_rows", rv["n_rows"])
    say(f"{run} rows per arm", dict(per))

print()
print("=" * 78)
print("BLOCK 9 -- stimulus set distinct-60 (appendix numbers)")
print("=" * 78)
sp = json.load(open(P("experiment-index-binding", "out", "sets", "distinct-60", "split.json"),
                    encoding="utf-8"))
for key in ("canvas", "tokens_per_image_expected", "n_items", "seed", "background"):
    say(f"split.json {key}", sp[key])
say("split.json len(fit_ids)", len(sp["fit_ids"]))
say("split.json len(test_ids)", len(sp["test_ids"]))
man = [json.loads(l) for l in open(P("experiment-index-binding", "out", "sets", "distinct-60",
                                     "manifest.jsonl"), encoding="utf-8")]
scenes = [s for r in man for s in r["scenes"]]
say("manifest n items", len(man))
say("manifest radius min/max",
    (min(s["radius"] for s in scenes), max(s["radius"] for s in scenes)))
say("manifest shapes", sorted({s["shape"] for s in scenes}))
say("manifest colours", sorted({s["colour"] for s in scenes}))
say("manifest min margin from 448px canvas edge",
    min(min(s["cx"] - s["radius"], s["cy"] - s["radius"],
            448 - s["cx"] - s["radius"], 448 - s["cy"] - s["radius"]) for s in scenes))
say("manifest pairs differing in BOTH colour and shape",
    sum(1 for r in man if r["scenes"][0]["colour"] != r["scenes"][1]["colour"]
        and r["scenes"][0]["shape"] != r["scenes"][1]["shape"]))

print()
print("=" * 78)
print("BLOCK 10 -- clean accuracy at zero dose, accuracy at gate crossings (g8)")
print("=" * 78)
zacc = set()
atgate = set()
for arm, L in CELLS:
    for k, cond in g8[(arm, L)]["causal"]["conditions"].items():
        a = float(k.split("|")[3][1:])
        v = k.split("|")[1]
        n, share, acc, mass = rows_stats(cond["rows"])
        if a == 0.0:
            zacc.add(round(acc, 4))
        if v == "real" and share >= GATE2:
            atgate.add(round(acc, 4))
say("g8 accuracies at alpha = 0", sorted(zacc))
say("g8 fitted-arm accuracies at gate-crossing conditions", sorted(atgate))

print()
print("=" * 78)
print("BLOCK 11 -- inventory sweeps (arms, models, sets, colour/shape-task search)")
print("=" * 78)
import glob
inj = collections.Counter()
sets_used = collections.Counter()
models = collections.Counter()
shape_files = 0
for f in glob.glob(os.path.join(REL, "experiment-index-binding", "out", "**", "contrastive.json"),
                   recursive=True):
    with open(f, encoding="utf-8") as fh:
        d = json.load(fh)
    argv = (d.get("provenance") or {}).get("argv", [])
    if "--inject" in argv:
        for a in argv[argv.index("--inject") + 1].split(","):
            inj[a] += 1
    if "--set" in argv:
        sets_used[argv[argv.index("--set") + 1]] += 1
    if "--model" in argv:
        models[argv[argv.index("--model") + 1]] += 1
for f in glob.glob(os.path.join(REL, "experiment-index-binding", "out", "**", "*.json"),
                   recursive=True):
    t = open(f, encoding="utf-8", errors="ignore").read()
    if "Which image contains" in t or "Which picture has" in t:
        shape_files += 1
say("distinct arms injected anywhere in the bundle", sorted(inj))
say("stimulus sets referenced by any run", dict(sets_used))
say("models run anywhere", dict(models))
say("artifacts containing a colour or shape counterbalance query string", shape_files)
say("off-target ratio ||A_identity||/||B2|| at L27, L29, L31",
    [g8[("A_identity", L)]["geometry"]["norms"]["A_identity"][str(L)]
     / g8[("A_identity", L)]["geometry"]["norms"]["B2"][str(L)] for L in (27, 29, 31)])
