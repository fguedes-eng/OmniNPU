import numpy as np, tensorflow as tf, csv, re, sys, statistics as st
mode = sys.argv[1]
d = np.load("data/har_6ch.npz"); Xte, yte = d["Xte"], d["yte"]
idx = [int(r["test_idx"]) for r in csv.DictReader(open("results/e2_expected_pc.csv"))]
if mode == "gen":
    blob = open("models/modelB/modelB_fp32.tflite", "rb").read()
    it = tf.lite.Interpreter(model_content=blob, experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
    it.allocate_tensors(); i, o = it.get_input_details()[0], it.get_output_details()[0]
    W = Xte[idx].astype(np.float32); E = []
    for w in W:
        it.set_tensor(i["index"], w[None]); it.invoke(); E.append(it.get_tensor(o["index"])[0].copy())
    E = np.array(E); np.save("results/e2_expected_pc_fp32.npy", E)
    print("acc PC FP32 nas 100 janelas:", float(np.mean(E.argmax(1) == yte[idx])))
    with open("generated/modelB_fp32_data.h", "w") as f:
        f.write("#pragma once\n#include <stdint.h>\n#define MB_NUM_WIN 100\n#define MB_WIN_LEN 768\n")
        f.write("alignas(16) static const unsigned char g_modelB_data[] = {%s};\n" % ",".join(map(str, np.frombuffer(blob, np.uint8))))
        f.write("static const unsigned int g_modelB_len = %d;\n" % len(blob))
        f.write("static const float kHarWinF[MB_NUM_WIN][MB_WIN_LEN] = {" + ",".join("{" + ",".join("%.9g" % v for v in w.flatten()) + "}" for w in W) + "};\n")
        f.write("static const int8_t kHarLabel[MB_NUM_WIN] = {%s};\n" % ",".join(map(str, yte[idx])))
    print("ok:", len(blob), "bytes de modelo")
else:
    E = np.load("results/e2_expected_pc_fp32.npy"); out, lat, cfg, on = {}, [], None, False
    for line in open(sys.argv[2], encoding="utf-8", errors="ignore"):
        m = re.search(r"(BENCH_START|OUT|LAT|BENCH_END),[^\r\n]*", line)
        if not m: continue
        p = m.group(0).strip().split(",")
        if p[0] == "BENCH_START": cfg, on = p[1], True; print(m.group(0).strip())
        elif not on: continue
        elif p[0] == "OUT": out[int(p[2])] = (int(p[3]), np.array([float(v) for v in p[4:10]]))
        elif p[0] == "LAT": lat.append((int(p[2]), int(p[3])))
        elif p[0] == "BENCH_END": break
    ks = sorted(out)
    same = sum(int(out[k][1].argmax() == E[k].argmax()) for k in ks)
    hit = sum(int(out[k][1].argmax() == out[k][0]) for k in ks)
    mx = max(float(np.abs(out[k][1] - E[k]).max()) for k in ks)
    print(f"argmax igual ao PC: {same}/{len(ks)} | acerto on-device: {hit}/{len(ks)} | maior diferença de saída: {mx:.2e}")
    t = [x[1] for x in lat]
    if t:
        print(f"latência ({len(t)} execuções): média={st.mean(t)/1000:.3f} ms mediana={st.median(t)/1000:.3f} ms desvio={st.pstdev(t)/1000:.4f} ms min={min(t)/1000:.3f} max={max(t)/1000:.3f}")
        with open(f"results/e2_modelB_{cfg}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["config", "run", "t_us"]); [w.writerow([cfg, r, v]) for r, v in lat]