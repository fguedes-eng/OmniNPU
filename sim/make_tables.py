import pandas as pd
d = pd.read_csv("results/e6_sweep.csv")
d["cfg"] = d["shape"] + " " + d["dataflow"].str.upper()
for pes, g in d.groupby("pes"):
    p = g.pivot(index="cfg", columns="model", values="cycles")
    sl = p / p.min()
    gen = sl.assign(m=sl.mean(axis=1), w=sl.max(axis=1)).sort_values(["m", "w"]).index[0]
    print(f"\n== {pes} PEs == genérica: {gen}")
    for m in "AB":
        gain = 100 * (p.loc[gen, m] - p[m].min()) / p.loc[gen, m]
        print(f"  {m}: genérica {p.loc[gen, m]:,} | especializada {p[m].idxmin()} {p[m].min():,} | ganho {gain:.2f}%")
ms = {"A": {"nn_opt": 49.597, "nn_ansi": 437.074, "ref": 3334.768},
      "B": {"nn_opt": 4.871, "nn_ansi": 48.759, "ref": 475.658}}
rows = []
for m in "AB":
    M = int(d[d.model == m].macs.iloc[0])
    for k, v in ms[m].items():
        rows.append((m, f"ESP32-S3 {k} (medido)", M / (v * 1e-3 * 240e6)))
    for pes in (64, 256):
        rows.append((m, f"array {pes} PEs, melhor (simulado)", M / d[(d.model == m) & (d.pes == pes)].cycles.min()))
t = pd.DataFrame(rows, columns=["modelo", "plataforma", "mac_por_ciclo"])
print("\n", t.round(3).to_string(index=False))
t.to_csv("results/t_mac_por_ciclo.csv", index=False)