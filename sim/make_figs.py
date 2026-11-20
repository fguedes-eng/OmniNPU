import pandas as pd, numpy as np, matplotlib, os
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.makedirs("results/figs", exist_ok=True)
d = pd.read_csv("results/e6_sweep.csv"); d["cfg"] = d["shape"] + " " + d["dataflow"].str.upper()
lat = {}
for m, pre, ks in (("A", "e1_modelA_", ["nn_opt", "nn_ansi", "ref"]), ("B", "e2_modelB_", ["nn_opt", "nn_ansi", "ref", "fp32"])):
    for k in ks: lat[m, k] = pd.read_csv(f"results/{pre}{k}.csv").t_us.mean() / 1000
modes = ["nn_opt", "nn_ansi", "ref", "fp32"]; x = np.arange(4)
fig, ax = plt.subplots(figsize=(6, 4))
for i, m in enumerate("AB"):
    ax.bar(x + (i - .5) * .38, [lat.get((m, k), np.nan) for k in modes], .38, label=f"Modelo {m}")
ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(modes); ax.set_ylabel("latência (ms, escala log)")
ax.set_title("ESP32-S3, 240 MHz (INT8; fp32 só no Modelo B)"); ax.legend(); fig.tight_layout()
fig.savefig("results/figs/F2_latencia.png", dpi=200)
fig, axs = plt.subplots(2, 2, figsize=(8, 6))
for r, m in enumerate("AB"):
    for c, pes in enumerate((64, 256)):
        g = d[(d.model == m) & (d.pes == pes)]
        h = g.pivot(index="shape", columns="dataflow", values="cycles")[["os", "ws", "is"]]
        sl = h / h.values.min(); ax = axs[r, c]
        ax.imshow(sl.values, cmap="viridis_r"); ax.set_xticks(range(3)); ax.set_xticklabels(["OS", "WS", "IS"])
        ax.set_yticks(range(3)); ax.set_yticklabels(sl.index); ax.set_title(f"Modelo {m}, {pes} PEs")
        for (i, j), v in np.ndenumerate(sl.values): ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="w")
fig.suptitle("Slowdown = ciclos / melhor configuração do modelo (D1a)"); fig.tight_layout()
fig.savefig("results/figs/F3_heatmap.png", dpi=200)
fig, axs = plt.subplots(1, 2, figsize=(8, 4))
for c, pes in enumerate((64, 256)):
    p = d[d.pes == pes].pivot(index="cfg", columns="model", values="cycles"); sl = p / p.min()
    gen = sl.assign(m=sl.mean(axis=1), w=sl.max(axis=1)).sort_values(["m", "w"]).index[0]; ax = axs[c]
    for i, m in enumerate("AB"):
        rt = p.loc[gen, m] / p[m].min()
        ax.bar(i - .2, rt, .4, color="C0", label="genérica" if i == 0 else None)
        ax.bar(i + .2, 1.0, .4, color="C1", label="especializada" if i == 0 else None)
        ax.text(i - .2, rt, f"{(rt - 1) * 100:.2f}%", ha="center", va="bottom")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["A", "B"]); ax.set_title(f"{pes} PEs (genérica: {gen})")
    ax.set_ylabel("ciclos relativos à especializada"); ax.set_ylim(.9, 1.1); ax.legend()
fig.tight_layout(); fig.savefig("results/figs/F5_generico_vs_especializado.png", dpi=200)
print("ok: results/figs/")