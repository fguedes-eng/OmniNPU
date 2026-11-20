import json, random, shutil, os, csv

INST = "data/coco/annotations/instances_val2017.json"
KP = "data/coco/annotations/person_keypoints_val2017.json"
IMG = "data/coco/val2017"
OUT = "data/modelA_images"
N = 10           # imagens por classe
POS_MIN = 0.15   # a pessoa ocupa >= 15% da imagem
MIN_KP = 10      # >= 10 dos 17 pontos do corpo visíveis
EXCLUDE = set()  # coco_id removidos por inspeção visual
rng = random.Random(42)

inst = json.load(open(INST, encoding="utf-8"))
kp = json.load(open(KP, encoding="utf-8"))
imgs = {i["id"]: i for i in inst["images"]}

has_person = {a["image_id"] for a in inst["annotations"] if a["category_id"] == 1}

good = set()
for a in kp["annotations"]:
    if a.get("iscrowd", 0) or a["num_keypoints"] < MIN_KP:
        continue
    im = imgs[a["image_id"]]
    if a["bbox"][2] * a["bbox"][3] / (im["width"] * im["height"]) >= POS_MIN:
        good.add(a["image_id"])

pos = sorted(good)
neg = sorted(i for i in imgs if i not in has_person)

picked = {}
for label, pool in (("person", pos), ("noperson", neg)):
    order = pool[:]
    rng.shuffle(order)
    picked[label] = [i for i in order if i not in EXCLUDE][:N]

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))

rows = []
for label in ("person", "noperson"):
    for k, iid in enumerate(picked[label], 1):
        im = imgs[iid]
        name = f"{label}_{k:02d}"
        shutil.copy(os.path.join(IMG, im["file_name"]), os.path.join(OUT, name + ".jpg"))
        rows.append([name, iid, im["file_name"], im["coco_url"], im["license"]])

with open("data/modelA_images_manifest.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "coco_id", "file_name", "coco_url", "license"])
    w.writerows(rows)

print("positivas elegíveis:", len(pos), "| negativas elegíveis:", len(neg))
print("excluídas manualmente:", sorted(EXCLUDE))
print("copiadas:", len(rows))