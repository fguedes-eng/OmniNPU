import sys, os, math
import tensorflow as tf
src, dst = sys.argv[1], sys.argv[2]
it = tf.lite.Interpreter(src, experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
it.allocate_tensors()
T = {t["index"]: t for t in it.get_tensor_details()}
def stride(i, k, o):
    for s in (1, 2, 3, 4):
        if math.ceil(i / s) == o or (i - k) // s + 1 == o: return s
    raise ValueError((i, k, o))
rows, tot, n = [], 0, 0
for op in it._get_ops_details():
    nm = op["op_name"]
    if nm not in ("CONV_2D", "DEPTHWISE_CONV_2D", "FULLY_CONNECTED"): continue
    x, w, y = (T[op["inputs"][0]]["shape"], T[op["inputs"][1]]["shape"], T[op["outputs"][0]]["shape"])
    n += 1
    if nm == "FULLY_CONNECTED":
        cin, cout = int(w[1]), int(w[0])
        rows.append((f"fc{n}", 1, 1, 1, 1, cin, cout, 1)); m = cin * cout
    else:
        ih, iw, kh, kw, oh, ow = int(x[1]), int(x[2]), int(w[1]), int(w[2]), int(y[1]), int(y[2])
        sh, sw = stride(ih, kh, oh), stride(iw, kw, ow)
        if ih > 1 and sh != sw: print("AVISO: strides diferentes na camada", n, sh, sw)
        s = sw if ih == 1 else sh
        hp, wp = (oh - 1) * s + kh, (ow - 1) * s + kw
        cout = int(y[3]); cin = 1 if nm == "DEPTHWISE_CONV_2D" else int(x[3])
        assert (hp - kh) // s + 1 == oh and (wp - kw) // s + 1 == ow
        rows.append((f"{'dw' if cin == 1 and nm == 'DEPTHWISE_CONV_2D' else 'cv'}{n}", hp, wp, kh, kw, cin, cout, s))
        m = oh * ow * kh * kw * cin * cout
    tot += m
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, "w") as f:
    f.write("Layer name, IFMAP Height, IFMAP Width, Filter Height, Filter Width, Channels, Num Filter, Strides,\n")
    for r in rows: f.write(", ".join(map(str, r)) + ",\n")
print(f"{dst}: {len(rows)} camadas, MACs totais = {tot:,}")