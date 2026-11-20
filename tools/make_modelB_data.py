import numpy as np, tensorflow as tf, csv
d = np.load("data/har_6ch.npz"); Xte, yte = d["Xte"], d["yte"]
blob = open("models/modelB/modelB_int8.tflite", "rb").read()
it = tf.lite.Interpreter(model_content=blob, experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
it.allocate_tensors(); i, o = it.get_input_details()[0], it.get_output_details()[0]
s, z = i["quantization"]
rng = np.random.default_rng(0)
idx = np.concatenate([rng.choice(np.where(yte == c)[0], n, replace=False) for c, n in zip(range(6), (17, 17, 17, 17, 16, 16))])
Q = np.clip(np.round(Xte[idx] / s + z), -128, 127).astype(np.int8)
exp = []
for q in Q:
    it.set_tensor(i["index"], q[None]); it.invoke(); exp.append(it.get_tensor(o["index"])[0].astype(int))
exp = np.array(exp); pred = exp.argmax(1)
with open("results/e2_expected_pc.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["k", "test_idx", "label"] + [f"o{c}" for c in range(6)] + ["pred"])
    for k in range(len(idx)): w.writerow([k, int(idx[k]), int(yte[idx[k]])] + exp[k].tolist() + [int(pred[k])])
print("acc PC INT8 nas 100 janelas:", float(np.mean(pred == yte[idx])))
arr = lambda a: ",".join(map(str, a))
with open("generated/modelB_data.h", "w") as f:
    f.write("#pragma once\n#include <stdint.h>\n#define MB_NUM_WIN 100\n#define MB_WIN_LEN 768\n")
    f.write(f"alignas(16) static const unsigned char g_modelB_data[] = {{{arr(np.frombuffer(blob, np.uint8))}}};\n")
    f.write(f"static const unsigned int g_modelB_len = {len(blob)};\n")
    f.write("static const int8_t kHarWin[MB_NUM_WIN][MB_WIN_LEN] = {" + ",".join("{" + arr(q.flatten()) + "}" for q in Q) + "};\n")
    f.write(f"static const int8_t kHarLabel[MB_NUM_WIN] = {{{arr(yte[idx])}}};\n")
    f.write("static const int8_t kHarExpected[MB_NUM_WIN][6] = {" + ",".join("{" + arr(e) + "}" for e in exp) + "};\n")
print("ok:", len(blob), "bytes de modelo;", len(idx), "janelas")