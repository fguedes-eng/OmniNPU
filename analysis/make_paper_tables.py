import pandas as pd, os, re, pathlib
os.makedirs("paper/tables", exist_ok=True)
fi = lambda n: f"{int(round(n)):,}".replace(",", ".")
ff = lambda x, k=3: f"{x:.{k}f}".replace(".", ",")
def tex(name, header, rows, cols):
    esc = lambda c: str(c).replace("_", r"\_")
    body = "\n".join(" & ".join(esc(c) for c in r) + r" \\" for r in rows)
    s = "\\begin{tabular}{" + cols + "}\n\\toprule\n" + " & ".join(header) + " \\\\\n\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n"
    pathlib.Path(f"paper/tables/{name}.tex").write_text(s, encoding="utf-8"); print(f"\n== {name} ==\n{s}")
arena = lambda p: int(re.search(r"arena_used=(\d+)", open(p, encoding="utf-8", errors="ignore").read()).group(1))
kb = lambda p: os.path.getsize(p) / 1024
MA, MB8, MB32 = "models/modelA/person_detect.tflite", "models/modelB/modelB_int8.tflite", "models/modelB/modelB_fp32.tflite"
specs = [("A (INT8)", "nn_opt", "results/e1_modelA_nn_opt.csv", "results/raw_nn_opt.log", MA),
         ("A (INT8)", "nn_ansi", "results/e1_modelA_nn_ansi.csv", "results/raw_nn_ansi.log", MA),
         ("A (INT8)", "ref", "results/e1_modelA_ref.csv", "results/raw_ref.log", MA),
         ("B (INT8)", "nn_opt", "results/e2_modelB_nn_opt.csv", "results/raw_modelB_nn_opt.log", MB8),
         ("B (INT8)", "nn_ansi", "results/e2_modelB_nn_ansi.csv", "results/raw_modelB_nn_ansi.log", MB8),
         ("B (INT8)", "ref", "results/e2_modelB_ref.csv", "results/raw_modelB_ref.log", MB8),
         ("B (FP32)", "fp32", "results/e2_modelB_fp32.csv", "results/raw_modelB_fp32.log", MB32)]
lat, rows = {}, []
for mod, k, c, lg, mp in specs:
    t = pd.read_csv(c).t_us / 1000; lat[mod, k] = t.mean()
    rows.append([mod, k, ff(t.mean()), ff(t.std(ddof=1), 4), fi(arena(lg)), ff(kb(mp), 1)])
tex("T3_esp32", ["Modelo", "Kernel", "Latência (ms)", "Desvio (ms)", "Arena usada (B)", "Modelo (KB)"], rows, "llrrrr")
e = pd.read_csv("results/e2_pc.csv").set_index("variant")
r4 = [[v.upper(), ff(100 * e.loc[v, "acc_test"], 2) + r"\%", ff(e.loc[v, "size_kb"], 1), ff(lat[mod, k]), fi(arena(lg))]
      for v, mod, k, lg in (("fp32", "B (FP32)", "fp32", "results/raw_modelB_fp32.log"), ("int8", "B (INT8)", "nn_opt", "results/raw_modelB_nn_opt.log"))]
tex("T4_quantizacao", ["Variante", "Acurácia (teste)", "Tamanho (KB)", "Latência (ms)", "Arena (B)"], r4, "lrrrr")
d = pd.read_csv("results/e6_sweep.csv"); d["cfg"] = d["shape"] + " " + d["dataflow"].str.upper()
t6, t7 = [], []
for pes in (64, 256):
    p = d[d.pes == pes].pivot(index="cfg", columns="model", values="cycles"); sl = p / p.min()
    gen = sl.assign(m=sl.mean(axis=1), w=sl.max(axis=1)).sort_values(["m", "w"]).index[0]
    for m in "AB":
        t6.append([m, pes, p[m].idxmin(), fi(p[m].min()), gen, fi(p.loc[gen, m])])
        t7.append([m, pes, ff(100 * (p.loc[gen, m] - p[m].min()) / p.loc[gen, m], 2) + r"\%"])
tex("T6_melhores", ["Modelo", "PEs", "Melhor config.", "Ciclos", "Genérica", "Ciclos"], t6, "lrlrlr")
tex("T7_ganho_D1a", ["Modelo", "PEs", "Ganho da especialização"], t7, "lrr")
b = pd.read_csv("results/e6_d1b.csv")
tex("T7b_D1b", ["PEs", "Config. (A)", "Ciclos D1a", "Ciclos D1b", "Razão"],
    [[r.pes, r.config, fi(r.cycles_D1a), fi(r.cycles_D1b), ff(r.razao, 2)] for r in b.itertuples()], "rlrrr")
tex("T8_dados", ["Modelo", "Entrada bruta (B)", "Saída (B)", "Redução"],
    [["A (imagem 96x96x1)", fi(9216), "2 (escores) / 1 (classe)", "4.608x / 9.216x"],
     ["B (IMU 128x6, int16 supos.)", fi(1536), "6 (escores) / 1 (classe)", "256x / 1.536x"]], "lrrr")
m = pd.read_csv("results/t_mac_por_ciclo.csv")
tex("T9_mac_ciclo", ["Modelo", "Plataforma", "MAC/ciclo"], [[r.modelo, r.plataforma, ff(r.mac_por_ciclo)] for r in m.itertuples()], "llr")