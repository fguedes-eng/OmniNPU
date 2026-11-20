import numpy as np, tensorflow as tf, csv
d = np.load("data/har_6ch.npz"); X, Xte, yte = d["Xtr"], d["Xte"], d["yte"]
m = tf.keras.models.load_model("models/modelB/modelB_fp32.keras")
rep = X[np.random.default_rng(0).choice(len(X), 300, replace=False)]
def convert(q):
    c = tf.lite.TFLiteConverter.from_keras_model(m)
    if q:
        c.optimizations = [tf.lite.Optimize.DEFAULT]
        c.representative_dataset = lambda: ([r[None]] for r in rep)
        c.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
        c.inference_input_type = c.inference_output_type = tf.int8
    return c.convert()
def acc(blob):
    it = tf.lite.Interpreter(model_content=blob, experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
    it.allocate_tensors(); i, o = it.get_input_details()[0], it.get_output_details()[0]; p = []
    for x in Xte:
        x = x[None]
        if i["dtype"] == np.int8:
            s, z = i["quantization"]; x = np.clip(np.round(x / s + z), -128, 127).astype(np.int8)
        it.set_tensor(i["index"], x); it.invoke(); p.append(int(np.argmax(it.get_tensor(o["index"])[0])))
    return float(np.mean(np.array(p) == yte)), i, o
rows = []
for name, q in (("fp32", False), ("int8", True)):
    b = convert(q); open(f"models/modelB/modelB_{name}.tflite", "wb").write(b)
    a, i, o = acc(b); rows.append([name, a, len(b) / 1024]); print(f"{name}: acc={a:.4f} tamanho={len(b)/1024:.1f} KB")
    if q: print("entrada:", i["quantization"], "| saída:", o["quantization"])
print(f"Δacc (int8 − fp32) = {rows[1][1] - rows[0][1]:+.4f}")
with open("results/e2_pc.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["variant", "acc_test", "size_kb"]); w.writerows(rows)