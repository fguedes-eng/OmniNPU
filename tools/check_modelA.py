import csv, re, sys, statistics as st

log = sys.argv[1]
exp = {r["image"]: (int(r["out0_int8"]), int(r["out1_int8"]))
       for r in csv.DictReader(open("results/e1_expected_pc.csv"))}
out, lat, cfg, started = {}, [], None, False

for line in open(log, encoding="utf-8", errors="ignore"):
    m = re.search(r"(BENCH_START|OUT|LAT|BENCH_END),[^\r\n]*", line)
    if not m:
        continue
    p = m.group(0).strip().split(",")
    if p[0] == "BENCH_START":
        cfg, started = p[1], True
        print(m.group(0).strip())
    elif not started:
        continue
    elif p[0] == "OUT":
        out[p[2]] = (int(p[3]), int(p[4]), int(p[5]))
    elif p[0] == "LAT":
        lat.append((int(p[3]), int(p[4])))
    elif p[0] == "BENCH_END":
        break

ok = [n for n in exp if n in out and out[n][:2] == exp[n]]
bad = [n for n in exp if n not in out or out[n][:2] != exp[n]]
print(f"concordância bit a bit com o PC: {len(ok)}/{len(exp)}")
if bad:
    print("divergentes:", bad)

t = [x[1] for x in lat]
if t:
    print(f"latência ({len(t)} execuções): média={st.mean(t)/1000:.3f} ms  "
          f"mediana={st.median(t)/1000:.3f} ms  desvio={st.pstdev(t)/1000:.4f} ms  "
          f"min={min(t)/1000:.3f}  max={max(t)/1000:.3f}")
    with open(f"results/e1_modelA_{cfg}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["config", "run", "t_us"])
        for r, v in lat:
            w.writerow([cfg, r, v])