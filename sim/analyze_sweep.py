
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "results" / "e6_sweep.csv"
OUTPUT = ROOT / "results" / "e6_analysis.csv"

# Lê os resultados já produzidos pelo SCALE-Sim.
with INPUT.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Converte os campos numéricos.
for r in rows:
    for field in ("pes", "cycles", "macs"):
        r[field] = int(r[field])

# Cada configuração é identificada por formato do array e dataflow.
def config(r):
    return (r["shape"], r["dataflow"])

# Separa os resultados por orçamento de PEs e modelo.
groups = {}
for pes in (64, 256):
    groups[pes] = {}
    for model in ("A", "B"):
        subset = [
            r for r in rows
            if r["pes"] == pes and r["model"] == model
        ]
        groups[pes][model] = subset

        configs = [config(r) for r in subset]
        if len(subset) != 9 or len(set(configs)) != 9:
            raise RuntimeError(
                f"Esperadas 9 configurações únicas: Modelo {model}, {pes} PEs. "
                f"Encontradas: {len(set(configs))}"
            )

    configs_a = {config(r) for r in groups[pes]["A"]}
    configs_b = {config(r) for r in groups[pes]["B"]}
    if configs_a != configs_b:
        raise RuntimeError(f"Modelos A e B não têm as mesmas configurações: {pes} PEs")

if len(rows) != 36:
    raise RuntimeError(f"Esperadas 36 linhas; encontradas {len(rows)}")

report = []

for pes in (64, 256):
    a = groups[pes]["A"]
    b = groups[pes]["B"]

    # Melhor configuração especializada: menor número de ciclos
    # para cada modelo, independentemente.
    best_a = min(a, key=lambda r: r["cycles"])
    best_b = min(b, key=lambda r: r["cycles"])

    best_cycles = {
        "A": best_a["cycles"],
        "B": best_b["cycles"],
    }

    # Avalia cada configuração como uma possível NPU genérica.
    candidates = []
    for ra in a:
        key = config(ra)
        rb = next(r for r in b if config(r) == key)

        slowdown_a = ra["cycles"] / best_cycles["A"]
        slowdown_b = rb["cycles"] / best_cycles["B"]

        candidates.append({
            "shape": key[0],
            "dataflow": key[1],
            "A": ra,
            "B": rb,
            "slowdown_A": slowdown_a,
            "slowdown_B": slowdown_b,
            "mean_slowdown": (slowdown_a + slowdown_b) / 2,
            "worst_slowdown": max(slowdown_a, slowdown_b),
        })

    # Menor média; empate: menor pior slowdown.
    # Os últimos critérios tornam o desempate reproduzível.
    generic = min(
        candidates,
        key=lambda c: (
            c["mean_slowdown"],
            c["worst_slowdown"],
            c["A"]["cycles"] + c["B"]["cycles"],
            c["shape"],
            c["dataflow"],
        ),
    )

    print(f"\n========== {pes} PEs ==========")
    print(
        f"GENÉRICA: {generic['shape']} {generic['dataflow'].upper()} "
        f"| slowdown médio: {generic['mean_slowdown']:.4f} "
        f"| pior slowdown: {generic['worst_slowdown']:.4f}"
    )

    for model, specialized in (("A", best_a), ("B", best_b)):
        generic_row = generic[model]
        gain = (
            (generic_row["cycles"] - specialized["cycles"])
            / generic_row["cycles"] * 100
        )
        slowdown = generic_row["cycles"] / specialized["cycles"]

        print(
            f"Modelo {model}: "
            f"genérica = {generic_row['cycles']:,} ciclos; "
            f"especializada = {specialized['shape']} "
            f"{specialized['dataflow'].upper()} "
            f"({specialized['cycles']:,} ciclos); "
            f"slowdown genérico = {slowdown:.4f}; "
            f"ganho da especialização = {gain:.2f}%"
        )

        report.append({
            "pes": pes,
            "model": model,
            "generic_shape": generic["shape"],
            "generic_dataflow": generic["dataflow"],
            "generic_cycles": generic_row["cycles"],
            "specialized_shape": specialized["shape"],
            "specialized_dataflow": specialized["dataflow"],
            "specialized_cycles": specialized["cycles"],
            "generic_slowdown": round(slowdown, 6),
            "specialization_gain_pct": round(gain, 4),
            "generic_mean_slowdown": round(generic["mean_slowdown"], 6),
            "generic_worst_slowdown": round(generic["worst_slowdown"], 6),
        })

# Salva uma tabela com duas linhas por orçamento: uma para cada modelo.
fields = list(report[0].keys())
with OUTPUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(report)

print(f"\nAnálise salva em: {OUTPUT}")
print(f"Linhas analisadas: {len(rows)}")
print(f"Linhas no relatório: {len(report)}")
