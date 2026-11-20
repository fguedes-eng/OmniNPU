import subprocess, sys, pathlib, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parent.parent
SIM = ROOT / "sim" / "scale-sim-v3"
t = pd.read_csv(ROOT / "sim" / "topologies" / "modelA.csv", skipinitialspace=True)
t = t.loc[:, ~t.columns.str.startswith("Unnamed")]
dw = t["Layer name"].str.startswith("dw")
C = t.loc[dw, "Num Filter"].copy()
t2 = t.copy(); t2.loc[dw, "Num Filter"] = 1
p = ROOT / "sim" / "topologies" / "modelA_d1b.csv"
with open(p, "w") as f:
    f.write(", ".join(t2.columns) + ",\n")
    for _, r in t2.iterrows(): f.write(", ".join(str(v) for v in r.values) + ",\n")
sw = pd.read_csv(ROOT / "results" / "e6_sweep.csv")
rows = []
for pes, h, w, flow in [(64, 8, 8, "os"), (256, 16, 16, "os"), (256, 16, 16, "ws")]:
    name = f"A_{pes}_{h}x{w}_{flow}"
    out = ROOT / "sim" / "out" / (name + "_d1b")
    subprocess.run([sys.executable, "-m", "scalesim.scale", "-c", str(ROOT / "sim" / "configs" / (name + ".cfg")),
                    "-t", str(p), "-p", str(out)], cwd=SIM, capture_output=True, text=True, check=True)
    c = pd.read_csv(next(out.rglob("COMPUTE_REPORT.csv")), skipinitialspace=True)
    cyc = c["Total Cycles"].astype(int).copy()
    cyc.loc[dw.values] = cyc.loc[dw.values].values * C.values
    d1a = int(sw[(sw.model == "A") & (sw.pes == pes) & (sw["shape"] == f"{h}x{w}") & (sw.dataflow == flow)].cycles.iloc[0])
    rows.append((pes, f"{h}x{w} {flow.upper()}", d1a, int(cyc.sum())))
r = pd.DataFrame(rows, columns=["pes", "config", "cycles_D1a", "cycles_D1b"])
r["razao"] = (r.cycles_D1b / r.cycles_D1a).round(2)
print(r.to_string(index=False)); r.to_csv(ROOT / "results" / "e6_d1b.csv", index=False)