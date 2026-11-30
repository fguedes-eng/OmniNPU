# OmniNPU — NPU genérica ou especializada para um nó de borda multissensorial?

Projeto final da disciplina **IA376** (Unicamp/FEEC). Autor: Felipe Guedes de Oliveira.

> Convenção deste repositório: **(a preencher)** marca o que ainda não foi verificado. Nenhum número é escrito sem medição ou simulação; as tabelas e figuras são geradas por script a partir dos CSVs brutos em `results/`.

## O que é

No cenário **SmartCare** (cuidado de idosos em casa, com câmera e acelerômetro, processamento local), o projeto responde:

> **Vale usar um acelerador generalizado para os dois sensores ou dois aceleradores especializados, um por sensor?**

Duas redes INT8 servem de carga de trabalho:

| Modelo | Sensor | Rede | MACs | Origem |
| --- | --- | --- | --- | --- |
| A | Câmera | MobileNetV1 α=0,25, entrada 96×96×1, detecção de pessoa | 7.157.888 | `person_detection` do `esp-tflite-micro` (já quantizado) |
| B | Acelerômetro e giroscópio | CNN 1D, entrada 128×6, 6 atividades | 1.045.120 | treinada neste projeto no UCI-HAR |

O projeto tem duas etapas, ligadas pela métrica **MAC por ciclo** (MACs do modelo ÷ ciclos gastos), que não depende do clock:

1. **Hardware real (ESP32-S3):** latência, memória e efeito do ESP-NN em três modos de kernel; quantização FP32 contra INT8 no Modelo B; prova de que o chip reproduz o PC bit a bit.
2. **Simulação (SCALE-Sim):** 36 execuções (2 orçamentos de PEs × 3 formas × 3 dataflows × 2 modelos), com regras escolhidas e congeladas antes de rodar (`docs/PROTOCOLO.md`).

## Resultado em uma página

**Hardware (ESP32-S3, 240 MHz, 100 execuções, arena na SRAM interna).** Em todos os modos, as saídas do chip foram idênticas bit a bit às da referência no PC: 20/20 imagens (A) e 100/100 janelas (B).

| Modelo | Modo de kernel | Latência (ms) | Inferências/s | Arena usada (bytes) |
| --- | --- | --- | --- | --- |
| A | `nn_opt` (ESP-NN otimizado) | 49,597 | 20,2 | 120.992 |
| A | `nn_ansi` (ESP-NN em C) | 437,074 | 2,29 | 82.304 |
| A | `ref` (sem ESP-NN) | 3334,768 | 0,30 | 82.304 |
| B (INT8) | `nn_opt` | 4,871 | 205 | 19.552 |
| B (INT8) | `nn_ansi` | 48,759 | 20,5 | 11.216 |
| B (INT8) | `ref` | 475,658 | 2,10 | 11.216 |
| B (FP32) | `nn_opt` | 113,098 | 8,84 | 34.924 |

O ganho do ESP-NN vem de duas camadas: no A, `ref` → `nn_ansi` é 7,6× e `nn_ansi` → `nn_opt` é 8,8× (67× no total); no B, 9,8× e 10,0× (98× no total).

**Quantização do Modelo B (teste oficial do UCI-HAR, 2.947 janelas):**

| | FP32 | INT8 |
| --- | --- | --- |
| Acurácia | 88,39% | 88,36% |
| Tamanho do modelo | 100,4 KB | 35,2 KB |
| Latência no ESP32-S3 (`nn_opt`) | 113,098 ms | 4,871 ms |
| Arena usada | 34.924 B | 19.552 B |

**Simulação (ciclos; hipótese de depthwise D1a):**

| | 64 PEs | 256 PEs |
| --- | --- | --- |
| Genérica (menor média de slowdown entre A e B) | 8×8 OS | 16×16 OS |
| Ciclos do A / do B na genérica | 184.376 / 20.618 | 79.632 / 5.866 |
| Melhor só para o A | 8×8 OS: 184.376 | 16×16 WS: 79.458 |
| Melhor só para o B | 4×16 OS: 19.614 | 16×16 OS: 5.866 |
| Ganho da especializada, A / B | 0,00% / 4,87% | 0,22% / 0,00% |
| Utilização de MACs da genérica, A / B | 60,7% / 79,2% | 35,1% / 69,6% |

Ganho = (ciclos da genérica − ciclos da especializada) ÷ ciclos da genérica. A área é igual por construção (mesmo número de PEs).

**Sensibilidade ao depthwise (só o Modelo A, configurações finalistas; análise exploratória):**

| Configuração | D1a (ciclos) | D1b (ciclos) | Fator |
| --- | --- | --- | --- |
| 64 PEs, 8×8 OS | 184.376 | 466.502 | 2,53× |
| 256 PEs, 16×16 OS | 79.632 | 343.052 | 4,31× |
| 256 PEs, 16×16 WS | 79.458 | 230.134 | 2,90× |

Sob D1b, a 256 PEs, o WS é 32,9% melhor que o OS no A, mas no B o OS segue melhor (WS 45,4% pior). Uma genérica OS faz o A perder 32,9%; uma genérica WS faz o B perder 31,2%.

**MAC por ciclo efetivo:**

| | Modelo A | Modelo B |
| --- | --- | --- |
| ESP32-S3 `ref` | 0,009 | 0,009 |
| ESP32-S3 `nn_ansi` | 0,068 | 0,089 |
| ESP32-S3 `nn_opt` | 0,601 | 0,894 |
| Array 64 PEs (melhor configuração) | 38,8 | 53,3 |
| Array 256 PEs (melhor configuração) | 90,1 | 178,2 |

### Conclusão

Uma única NPU genérica atende bem aos dois sensores **se o depthwise puder ser mapeado com eficiência**: sob D1a, especializar rende no máximo 4,87% em ciclos com a mesma área. Sob a hipótese pessimista D1b, o ganho vai a cerca de 31% a 33% (duas configurações apenas). A resposta depende, portanto, de como o depthwise é tratado, e só um modelo de hardware real (RTL ou FPGA) resolve essa incerteza. Quadruplicar os PEs não escala: o A fica só 2,3× mais rápido (184.376 → 79.632 ciclos).

## Como ler os números com cuidado

- **O ESP32-S3 não é a NPU.** Ele serve de âncora: prova que os modelos simulados são os mesmos que rodam no chip, dá a linha de base sem acelerador e fornece a unidade comum (MAC por ciclo). A resposta à pergunta de pesquisa vem só da simulação.
- **Comparar chip e array é comparar ordens de grandeza.** O tempo do chip inclui pooling, softmax e overhead do interpretador, que o simulador não modela; o array simulado assume banda e SRAM idealizadas.
- **Os valores da Espressif (≈54 ms com ESP-NN, ≈2300 ms sem) são alvo de validação, não resultado.** `nn_opt` ficou 8% abaixo de 54 ms. O modo `ref` ficou 45% acima de 2300 ms, fora do limite de 30% do protocolo, e a **causa não foi identificada** (nível de otimização e localização da arena foram descartados).
- **As 20 imagens do COCO validam concordância entre chip e PC, não acurácia.** Uma delas (`noperson_07`) é um falso positivo do modelo (≈69%), reproduzido igual no chip.
- **O ganho pode ser escrito de duas formas.** O protocolo define o ganho dividindo pelos ciclos da genérica (4,87% no B com 64 PEs). Dividindo pelos da especializada dá 5,12%; é a mesma diferença de 1.004 ciclos.

## Limitações assumidas

Sem sensores físicos (dados de datasets) e sem medição de energia. NPU simulada, não implementada em FPGA; sem teste de troca de modelos nem de concorrência entre sensores. Área = número de PEs (proxy), SRAM fixa em 64 KB por operando, banda fixa em 10 palavras por ciclo e sem análise de sensibilidade (D9). O simulador cobre só Conv, DWConv e FC (D5). O clock do acelerador é suposição (D7). A análise D1b é exploratória. O Modelo B usa uma de três sementes (88,39 / 87,95 / 83,41%), escolhida pela validação. **Detecção de queda não é implementada**: é a narrativa do SmartCare e trabalho futuro (D17). Todas as decisões metodológicas estão em `docs/DECISOES.md`.

## Estrutura

```
omninpu/
├── README.md
├── docs/          LOG.md  ENV.md  PROTOCOLO.md  DECISOES.md
├── models/        modelA/  modelB/
├── firmware/      (a organizar; hoje: person_detection/)
├── sim/           topologies/  configs/  run_sweep.py  numpy2.patch
├── analysis/      make_tables.py
├── tools/         scripts de preparação (modelo, imagens, topologias, checagens)
├── data/          modelA_images_manifest.csv  (imagens e datasets não são versionados)
├── results/       logs e CSVs brutos
└── paper/         main.tex  refs.bib  (a preencher)
```

## Ambiente

Versões completas em `docs/ENV.md`.

- **Placa:** ESP32-S3 (QFN56, rev. v0.2), 240 MHz, 8 MB de PSRAM, 16 MB de flash.
- **Firmware:** ESP-IDF **6.1.0**, `esp-tflite-micro` 1.4.3, ESP-NN 1.5.0, `-O2`. Wi-Fi e Bluetooth desligados nas medições.
- **PC:** Windows, PowerShell, Python 3.12, TensorFlow (a preencher a versão), `.venv` para análise e `.venv-sim` para o simulador.
- **SCALE-Sim:** repositório legado `scalesim-project/scale-sim-v3`, hash `f79d7bc39a80a21fc35bc667967b76a15b311f49` (`scalesim 2.0.2`), com patch local de uma linha (`sim/numpy2.patch`) por incompatibilidade com numpy 2.5.

## Como reproduzir

Os comandos abaixo são os registrados no projeto; os que ainda faltam estão marcados.

1. **Ambiente Python:** `py -3.12 -m venv .venv`, ativar e `pip install -r requirements.txt` **(a gerar `requirements.txt`)**.
2. **Modelo A** (extrair e gerar a cópia de referência do PC, ver D11):
   ```
   python tools\extract_model.py <person_detect_model_data.cc> models\modelA\person_detect.tflite
   python tools\fix_quant_dim.py models\modelA\person_detect.tflite models\modelA\person_detect_pc.tflite
   ```
3. **Imagens de teste:** baixar o COCO val2017 em `data/coco/` e rodar:
   ```
   python tools\pick_coco_images.py
   python tools\make_modelA_images.py
   ```
   Isso gera `generated/test_images.h` e `results/e1_expected_pc.csv`. A lista de IDs está em `data/modelA_images_manifest.csv`.
4. **Medições no ESP32-S3:** compilar e gravar `person_detection` nos três modos (`ref`, `nn_ansi`, `nn_opt`; configuração em `docs/ENV.md`), salvar o log em `results/raw_<modo>.log` e conferir com `python tools\check_modelA.py <log>`. **(a preencher: comandos de build e gravação)**
5. **Modelo B:** treino, quantização INT8 e medição no chip. **(a preencher: scripts e comandos)**
6. **Simulação:** gerar as topologias, congelar o protocolo e rodar o sweep:
   ```
   python sim\run_sweep.py freeze
   python sim\run_sweep.py <subcomando de execução>   (a preencher)
   ```
   O carimbo do congelamento fica em `results/e6_freeze.txt`.
7. **Tabelas e figuras:** `python analysis\make_tables.py` **(confirmar o caminho; o LOG cita `sim/make_tables.py` e `analyze_sweep.py`)**.

## Dados brutos

- `results/e1_modelA_<modo>.csv` (colunas `config, run, t_us`) e `results/raw_<modo>.log`, com `<modo>` em `ref`, `nn_ansi`, `nn_opt`.
- `results/e1_expected_pc.csv`: saídas int8 de referência do PC para as 20 imagens.
- `results/e6_freeze.txt`: carimbo do congelamento (data, hash do SCALE-Sim, banda, SHA-256 do protocolo e das topologias).
- `results/e6_d1b.csv`: sensibilidade ao depthwise. **(confirmar os nomes dos demais CSVs do sweep)**

## Créditos e licenças

Exemplo `person_detection` e `esp-tflite-micro` (Espressif/TensorFlow, Apache 2.0) · Visual Wake Words e COCO (anotações em licença aberta; imagens do Flickr com licenças variadas, uso local) · UCI-HAR (UCI Machine Learning Repository, id 240) · SCALE-Sim · ESP-NN. **(a preencher: licença deste repositório e conferência das licenças acima antes de publicar.)**

## Referências principais

- SENSEI (COINS 2025), Wiese, Kartsch, Guermandi, Benini. DOI 10.1109/COINS65080.2025.11125738.
- Boutros et al., ICM 2021 (NPU genérica contra especializada).
- SCALE-Sim.
