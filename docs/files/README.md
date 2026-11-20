# OmniNPU — NPU genérica ou especializada para um nó de borda multissensorial?

Projeto final da disciplina **IA376** (Unicamp/FEEC). Autor: Felipe Guedes de Oliveira.

> **Status:** em desenvolvimento (entrega final em novembro/2026). Seções marcadas com **(a preencher)** ainda não têm resultado verificado. Nenhum número deste repositório é preenchido sem medição ou simulação.

## O que é

No cenário **SmartCare** (cuidado de idosos em casa, com câmera e acelerômetro, processamento local), o projeto compara:

- **uma NPU genérica** que atende os dois sensores, e
- **duas NPUs especializadas**, uma por sensor.

Duas redes INT8 são usadas:

| Modelo | Sensor | Rede | Origem |
| --- | --- | --- | --- |
| A | Câmera | MobileNetV1 α=0,25, 96×96×1, detecção de pessoa | `person_detection` do `esp-tflite-micro` |
| B | Acelerômetro/giroscópio | CNN 1D, reconhecimento de 6 atividades | treinada neste projeto no UCI-HAR |

O projeto tem duas etapas:

1. **Hardware real (ESP32-S3):** latência, memória e efeito do ESP-NN (OFF/ON); quantização FP32 vs INT8 do Modelo B.
2. **Simulação (SCALE-Sim):** varredura de arrays de PEs com orçamento igual (iso-PE), regras pré-registradas (`docs/PROTOCOLO.md`), comparação genérico vs. especializado e MAC/ciclo efetivo.

**Limitações assumidas:** sem sensores físicos (datasets); NPU simulada (não em FPGA); sem teste real de troca de modelos nem de concorrência entre sensores. Detecção de queda **não** é implementada: é a narrativa do SmartCare e trabalho futuro (ver `docs/DECISOES.md`, D17).

## Estrutura

```
omninpu/
├── README.md
├── docs/          LOG.md  ENV.md  PROTOCOLO.md  DECISOES.md
├── models/        modelA/  modelB/
├── firmware/      (a organizar; hoje: person_detection/)
├── sim/           topologies/  configs/  run_sweep.py        (a preencher)
├── analysis/      make_tables.py                             (a preencher)
├── tools/         scripts de preparação (modelo, imagens, checagens)
├── results/       logs e CSVs brutos
└── paper/         main.tex  refs.bib                         (a preencher)
```

## Como reproduzir (rascunho; completar até 5 comandos no fim do projeto)

Versões congeladas em `docs/ENV.md`.

1. **Ambiente de firmware:** ESP-IDF v5.4.1; placa ESP32-S3. **(a preencher: comandos finais)**
2. **Ambiente Python:** `py -3.12 -m venv .venv`, ativar, `pip install -r requirements.txt`. **(a gerar `requirements.txt`)**
3. **Modelo A:** extrair o modelo e gerar a cópia de referência do PC:
   - `python tools\extract_model.py <person_detect_model_data.cc> models\modelA\person_detect.tflite`
   - `python tools\fix_quant_dim.py models\modelA\person_detect.tflite models\modelA\person_detect_pc.tflite`
4. **Imagens de teste:** baixar o COCO val2017 em `data/coco/` e rodar `python tools\pick_coco_images.py` e depois `python tools\make_modelA_images.py` (gera `generated/test_images.h` e `results/e1_expected_pc.csv`). As imagens não são versionadas; a lista de IDs está em `data/modelA_images_manifest.csv`.
5. **Medições no ESP32-S3:** compilar e gravar `person_detection` com ESP-NN OFF e ON, salvar o log e rodar `python tools\check_modelA.py <log>`. **(a preencher)**
6. **Modelo B, sweep do SCALE-Sim, tabelas e figuras:** **(a preencher)**

## Resultados

**(a preencher)** Tabelas e figuras são geradas por script a partir dos CSVs brutos, nunca à mão.

## Créditos e licenças

Exemplo `person_detection` e `esp-tflite-micro` (Espressif/TensorFlow, Apache 2.0) · Visual Wake Words e COCO · UCI-HAR · SCALE-Sim · ESP-NN. **(a preencher: licença deste repositório e conferência das licenças acima.)**

## Referências principais

- SENSEI (COINS 2025), Wiese, Kartsch, Guermandi, Benini. DOI 10.1109/COINS65080.2025.11125738.
- Boutros et al., ICM 2021 (NPU genérica vs. especializada).
- SCALE-Sim.
