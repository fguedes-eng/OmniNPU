import sys, flatbuffers
from tensorflow.lite.python import schema_py_generated as schema

src, dst = sys.argv[1], sys.argv[2]
buf = bytearray(open(src, "rb").read())
model = schema.ModelT.InitFromObj(schema.Model.GetRootAsModel(buf, 0))

fixed = []
for sg in model.subgraphs:
    for i, t in enumerate(sg.tensors):
        q = t.quantization
        if q is not None and t.shape is not None and q.quantizedDimension is not None:
            if q.quantizedDimension >= len(t.shape):
                fixed.append((i, list(t.shape), int(q.quantizedDimension)))
                q.quantizedDimension = 0

b = flatbuffers.Builder(1024)
b.Finish(model.Pack(b), b"TFL3")
open(dst, "wb").write(b.Output())

print("tensores corrigidos:", len(fixed))
for f in fixed:
    print("  tensor", f[0], "shape", f[1], "quantized_dimension era", f[2])