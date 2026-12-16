import json, numpy as np, pandas as pd, matplotlib.pyplot as plt

df = pd.read_csv("results/benchmark_convergence_results.csv")
L = df[df.algorithm == "Backtracking"].set_index("dataset_id").tour_length
c = df[df.algorithm == "CSA"].copy()
c["h"] = c.history.apply(json.loads)

fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.7), dpi=200)
for d in ["random_8", "clustered_8", "random_10", "clustered_10"]:
    H = np.array(c[c.dataset_id == d].h.tolist())
    ax[0].plot((100 * (H - L[d]) / L[d]).mean(0), label=d)
ax[0].set(xlabel="Vòng lặp", ylabel="Gap trung bình (%)",
          title="(a) Gap trung bình của 10 seed")
ax[0].legend(frameon=False)

for _, r in c[c.dataset_id == "random_10"].iterrows():
    ax[1].plot(r.h, lw=1.5 if r.seed in (7, 8) else 0.8,
               label=f"seed {int(r.seed)}" if r.seed in (7, 8) else None)
ax[1].axhline(L["random_10"], ls="--", color="k", lw=0.8)
ax[1].set(xlabel="Vòng lặp", ylabel="Độ dài tốt nhất",
          title="(b) random_10 theo từng seed")
ax[1].legend(frameon=False)

fig.tight_layout()
fig.savefig("results/convergence.png")