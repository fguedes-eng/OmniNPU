import glob, os, csv
import numpy as np
from PIL import Image
import tensorflow as tf

MODEL = "models/modelA/person_detect_pc.tflite"
IMG_DIR = "data/modelA_images"
OUT_H = "generated/test_images.h"
OUT_CSV = "results/e1_expected_pc.csv"

os.makedirs("generated", exist_ok=True)
os.makedirs("results", exist_ok=True)

def prep(path):
    im = Image.open(path).convert("L")
    w, h = im.size
    s = min(w, h)
    left, top = (w - s) // 2, (h - s) // 2
    im = im.crop((left, top, left + s, top + s)).resize((96, 96), Image.LANCZOS)
    return np.asarray(im, dtype=np.uint8)

files = sorted(glob.glob(os.path.join(IMG_DIR, "*.*")))
names = [os.path.splitext(os.path.basename(f))[0] for f in files]
imgs = [prep(f) for f in files]

interp = tf.lite.Interpreter(
    model_path=MODEL,
    experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
interp.allocate_tensors()
inp = interp.get_input_details()[0]
out = interp.get_output_details()[0]

rows = []
for n, a in zip(names, imgs):
    q = (a.astype(np.int16) - 128).astype(np.int8).reshape(1, 96, 96, 1)
    interp.set_tensor(inp["index"], q)
    interp.invoke()
    o = interp.get_tensor(out["index"])[0]
    rows.append([n, int(o[0]), int(o[1]), int(np.argmax(o))])
    print(n, o, "-> classe", int(np.argmax(o)))

with open(OUT_CSV, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["image", "out0_int8", "out1_int8", "argmax"])
    w.writerows(rows)

with open(OUT_H, "w") as f:
    f.write("#pragma once\n#include <stdint.h>\n")
    f.write(f"#define NUM_TEST_IMAGES {len(imgs)}\n")
    f.write("static const int8_t kTestImages[NUM_TEST_IMAGES][96*96] = {\n")
    for a in imgs:
        q = (a.astype(np.int16) - 128).flatten()
        f.write("{" + ",".join(map(str, q)) + "},\n")
    f.write("};\n")
    f.write("static const char* const kTestNames[NUM_TEST_IMAGES] = {" +
            ",".join(f'"{n}"' for n in names) + "};\n")
print("ok:", len(imgs), "imagens")