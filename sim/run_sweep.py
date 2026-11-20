import sys, re, csv, subprocess, hashlib, datetime, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIM = ROOT / "sim" / "scale-sim-v3"
OUT = ROOT / "results" / "e6_sweep.csv"
BW = 10
SHAPES = {64: [(8, 8), (4, 16), (16, 4)], 256: [(16, 16), (8, 32), (32, 8)]}
FLOWS = ["os", "ws", "is"]
TOPO = {"A": ROOT / "sim" / "topologies" / "modelA.csv", "B": ROOT / "sim" / "topologies" / "modelB.csv"}
FIELDS = ["model", "shape", "pes", "dataflow", "cycles", "cycles_prefetch", "stalls", "util_macs", "dram_reads", "dram_writes", "macs"]

def macs(topo):
    d = pd.read_csv(topo, skipinitialspace=True)
    d = d.loc[:, ~d.columns.str.startswith("Unnamed")]
    h, w, kh, kw, c, n, s = (d[col] for col in d.columns[1:8])
    return int((((h - kh) // s + 1) * ((w - kw) // s + 1) * kh * kw * c * n).sum())

def run(model, pes, hw, flow):
    h, w = hw
    name = f"{model}_{pes}_{h}x{w}_{flow}"
    cfg = (SIM / "configs" / "scale.cfg").read_text()
    for key, val in (("run_name", name), ("ArrayHeight", h), ("ArrayWidth", w), ("Dataflow", flow),
                     ("Bandwidth", BW), ("InterfaceBandwidth", "USER")):
        cfg = re.sub(rf"(?m)^{key}\s*[:=].*$", f"{key} : {val}", cfg)
    cdir = ROOT / "sim" / "configs"; cdir.mkdir(parents=True, exist_ok=True)
    cfgp = cdir / f"{name}.cfg"; cfgp.write_text(cfg)
    logdir = ROOT / "sim" / "out" / name
    r = subprocess.run([sys.executable, "-m", "scalesim.scale", "-c", str(cfgp), "-t", str(TOPO[model]), "-p", str(logdir)],
                       cwd=SIM, capture_output=True, text=True)
    rep = list(logdir.rglob("COMPUTE_REPORT.csv"))
    if r.returncode or not rep:
        raise RuntimeError(name + "\n" + r.stdout[-800:] + r.stderr[-800:])
    c = pd.read_csv(rep[0], skipinitialspace=True)
    d = pd.read_csv(rep[0].parent / "DETAILED_ACCESS_REPORT.csv", skipinitialspace=True)
    cyc = int(c["Total Cycles"].sum()); m = macs(TOPO[model])
    return dict(model=model, shape=f"{h}x{w}", pes=pes, dataflow=flow, cycles=cyc,
                cycles_prefetch=int(c["Total Cycles (incl. prefetch)"].sum()), stalls=int(c["Stall Cycles"].sum()),
                util_macs=round(100 * m / (cyc * pes), 3),
                dram_reads=int(d["DRAM IFMAP Reads"].sum() + d["DRAM Filter Reads"].sum()),
                dram_writes=int(d["DRAM OFMAP Writes"].sum()), macs=m)

def check():
    d = pd.read_csv(OUT)
    bad = d[(d.cycles < d.macs / d.pes) | (d.util_macs < 0) | (d.util_macs > 100)]
    print("linhas:", len(d), "| violações das checagens:", len(bad))
    if len(bad): print(bad)

def freeze():
    sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]
    gh = subprocess.run(["git", "-C", str(SIM), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    txt = (f"congelado_em={datetime.datetime.now():%Y-%m-%d %H:%M:%S}\nscalesim_hash={gh}\nbandwidth={BW}\n"
           f"protocolo_sha256={sha(ROOT / 'docs' / 'files' / 'PROTOCOLO.md')}\nmodelA_csv_sha256={sha(TOPO['A'])}\nmodelB_csv_sha256={sha(TOPO['B'])}\n")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "e6_freeze.txt").write_text(txt); print(txt)

mode = sys.argv[1]
if mode == "freeze": freeze()
elif mode == "check": check()
elif mode == "repro":
    a, b = run("B", 64, (8, 8), "os"), run("B", 64, (8, 8), "os")
    print("repro:", "IDÊNTICO" if a == b else f"DIFERENTE {a} {b}")
else:
    done = set()
    if OUT.exists():
        done = {(r["model"], r["shape"], int(r["pes"]), r["dataflow"]) for r in csv.DictReader(open(OUT))}
    new = not OUT.exists(); OUT.parent.mkdir(exist_ok=True)
    f = open(OUT, "a", newline=""); w = csv.DictWriter(f, FIELDS)
    if new: w.writeheader()
    for model in mode:
        for pes, shapes in SHAPES.items():
            for hw in shapes:
                for flow in FLOWS:
                    if (model, f"{hw[0]}x{hw[1]}", pes, flow) in done: continue
                    row = run(model, pes, hw, flow); w.writerow(row); f.flush(); print(row, flush=True)
    f.close(); check()