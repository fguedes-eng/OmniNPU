import csv, re, sys, statistics as st
exp = {int(r["k"]): [int(r[f"o{c}"]) for c in range(6)] for r in csv.DictReader(open("results/e2_expected_pc.csv"))}
out, lat, cfg, on = {}, [], None, False
for line in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    m = re.search(r"(BENCH_START|OUT|LAT|BENCH_END),[^\r\n]*", line)
    if not m: continue
    p = m.group(0).strip().split(",")
    if p[0] == "BENCH_START": cfg, on = p[1], True; print(m.group(0).strip())
    elif not on: continue
    elif p[0] == "OUT": out[int(p[2])] = (int(p[3]), [int(v) for v in p[4:10]])
    elif p[0] == "LAT": lat.append((int(p[2]), int(p[3])))
    elif p[0] == "BENCH_END": break
ok = sum(1 for k in exp if k in out and out[k][1] == exp[k])
hit = sum(1 for k in out if max(range(6), key=lambda c: out[k][1][c]) == out[k][0])
print(f"concordância bit a bit com o PC: {ok}/{len(exp)} | acerto on-device: {hit}/{len(out)}")
t = [x[1] for x in lat]
if t:
    print(f"latência ({len(t)} execuções): média={st.mean(t)/1000:.3f} ms mediana={st.median(t)/1000:.3f} ms desvio={st.pstdev(t)/1000:.4f} ms min={min(t)/1000:.3f} max={max(t)/1000:.3f}")
    with open(f"results/e2_modelB_{cfg}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["config", "run", "t_us"]); [w.writerow([cfg, r, v]) for r, v in lat]