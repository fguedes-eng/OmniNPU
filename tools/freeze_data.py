import hashlib, glob, datetime, pathlib
fs = sorted(glob.glob("results/*.csv") + glob.glob("results/*.log") + glob.glob("results/*.npy")
            + glob.glob("results/figs/*.png") + glob.glob("models/*/*.tflite") + ["docs/files/PROTOCOLO.md"])
with open("results/data_freeze.txt", "w") as f:
    f.write(f"data_freeze={datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n")
    for p in fs: f.write(f"{hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]}  {p}\n")
print(len(fs), "arquivos registrados")