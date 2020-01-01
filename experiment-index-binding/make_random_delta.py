import torch
from idxbind.hooks import matched_random_direction

src = torch.load(r"out/partB/main/delta.pt", map_location="cpu")
prov = dict(src["provenance"])
delta = {k: matched_random_direction(v, seed=20260818 + int(k))
         for k, v in src["delta"].items()}
prov["transferred_from"] = None
prov["note"] = ("RANDOM DELTA. Every layer vector replaced by a norm matched random draw, "
                "seed 20260818 plus layer, from out/partB/main/delta.pt. Used ONLY "
                "to run the fourth design cell (random vector, sham signs). Not a fitted "
                "direction.")
torch.save({"delta": delta, "provenance": prov}, r"out/partB/delta-random.pt")
print("key type:", type(next(iter(src["delta"]))))
for k in src["delta"]:
    print(k,
          float(torch.linalg.vector_norm(src["delta"][k])),
          float(torch.linalg.vector_norm(delta[k])),
          "cos", float(torch.nn.functional.cosine_similarity(src["delta"][k].float().flatten(), delta[k].float().flatten(), dim=0)))
