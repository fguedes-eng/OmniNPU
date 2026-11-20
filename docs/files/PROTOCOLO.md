# PROTOCOLO.md — Protocolo experimental

> Este arquivo prova que as regras foram fixadas **antes** de olhar os resultados. Cada parte tem data e status.
> Última atualização: 17/11/2026.

---

## Parte 1 — Medição no ESP32-S3 (E1 Modelo A, E2 Modelo B)

**Status: VIGENTE** (definida em 17/11/2026, antes de qualquer medição).

### 1.1 Condições fixas
- ESP-IDF v5.4.1, mesmo `esp-tflite-micro`, mesma frequência de CPU (240 MHz, confirmar no menuconfig), mesmo nível de otimização (a confirmar no menuconfig; plano prevê `-O2`), Wi-Fi e Bluetooth desligados.
- Tensor arena na **SRAM interna** (`ARENA_IN_PSRAM 0`); o valor de `arena_external` é registrado em cada execução.
- Mesmas entradas em todos os modos. Modelo A: 20 imagens do COCO val2017 (regra em `DECISOES.md`, D13), já em 96×96 cinza, `int8 = uint8 − 128`.
- **Três modos de kernel (D19):** `ref` (sem ESP-NN, kernels de referência do TFLM), `nn_ansi` (ESP-NN em C) e `nn_opt` (ESP-NN otimizado para o S3). Confirmar o modo pelo `sdkconfig` e pela linha `BENCH_START` (`ref` / `nn_ansi` / `nn_opt`).

### 1.2 Procedimento (por modo)
1. **Concordância:** uma execução por imagem, nas 20 imagens (após 1 aquecimento não medido). Registrar as duas saídas int8 e o tempo de cada execução.
2. **Latência:** 10 aquecimentos + 100 execuções em **uma** imagem. Medir só em torno de `Invoke()` com `esp_timer_get_time()`. Sem `printf` dentro da região medida; `vTaskDelay(1)` entre execuções, fora da região.
3. Registrar `arena_used_bytes()` e o tamanho do binário (`idf.py size`).

### 1.3 Métricas e critérios
- **Concordância ESP32 × PC:** saídas int8 idênticas às de `results/e1_expected_pc.csv` (kernels de referência, D12). Meta: 20/20. Divergência: investigar antes de reportar.
- **Latência:** média, mediana, desvio, mínimo, máximo (e p95). Unidade: ms.
- **Plausibilidade:** comparar com a Espressif (≈54 ms com ESP-NN, ≈2300 ms sem, no S3 a 240 MHz). Desvio > 30%: investigar arena e frequência. Esses números são **alvo de validação**, nunca resultado do projeto.
- Modelo B: mesma lógica (concordância com o PC em 100 janelas de teste estratificadas, latência, arena); FP32 on-device só se funcionar em ~1 h; senão reportar só tamanho e acurácia no PC e declarar.

### 1.4 Dados brutos
- Logs: `results/raw_nn_opt.log`, `results/raw_nn_ansi.log`, `results/raw_ref.log`.
- CSVs: `results/e1_modelA_<modo>.csv` (colunas `config, run, t_us`), com `<modo>` em `ref`, `nn_ansi`, `nn_opt`.

---

## Parte 2 — Sweep no SCALE-Sim (E6) e genérico vs. especializado (E7)

**Status: CONGELADO ao rodar `python sim\run_sweep.py freeze`, antes de qualquer execução do sweep.**

- **Carimbo do congelamento:** `results/e6_freeze.txt` (data e hora, hash do SCALE-Sim, banda, SHA-256 deste arquivo e das topologias).
- **SCALE-Sim:** `scale-sim-v3` hash `f79d7bc39a80a21fc35bc667967b76a15b311f49`, com patch local de 1 linha (`sim/numpy2.patch`; ver `ENV.md`).

### 2.1 Espaço de busca
- Orçamentos de PEs: **64** (formas 8×8, 4×16, 16×4) e **256** (16×16, 8×32, 32×8).
- Dataflows: `os`, `ws`, `is`.
- SRAM: 64 KB por operando. Banda de memória: **10 palavras/ciclo** (`InterfaceBandwidth: USER`, `Bandwidth: 10`; valor padrão do `scale.cfg`; INT8 = 1 palavra por byte), fixa em todas as execuções e sem análise de sensibilidade (D9).
- Modelos: A e B (topologias geradas por script, MACs conferidos, D1a, D2, D3, D4).
- Total: 2 orçamentos × 3 formas × 3 dataflows × 2 modelos = **36 execuções**.

### 2.2 Regras de escolha (pré-registradas)
- **Ciclos:** `cycles` = soma, sobre as camadas, da coluna `Total Cycles` do `COMPUTE_REPORT.csv`; `stalls` = soma de `Stall Cycles`; `cycles_prefetch` = soma de `Total Cycles (incl. prefetch)` (visão secundária; inclui a carga inicial da SRAM). As regras abaixo usam `cycles`. `util_macs` = MACs / (PEs × `cycles`).
- `slowdown(config, modelo) = ciclos(config, modelo) / melhor_ciclo_do_modelo_dentro_do_mesmo_orçamento_de_PEs`.
- **Genérico(P)** = a configuração que minimiza a **média** do `slowdown` entre A e B no orçamento P. Desempate: menor pior caso.
- **Especializado_m(P)** = a configuração de menor ciclo do modelo m no orçamento P.
- **Ganho_m(P)** = (ciclos_genérico − ciclos_especializado) / ciclos_genérico.
- **Área** = nº de PEs (proxy; D6). D1b (depthwise pessimista) só nas configs finalistas do Modelo A.

### 2.3 Checagens automáticas
- MACs recalculados da topologia = MACs analíticos por camada (A ≈ 7 M, B ≈ 1 M, ordens de grandeza a confirmar).
- `ciclos ≥ MACs / PEs`.
- Utilização entre 0 e 100%.
- Uma config rodada duas vezes dá resultado idêntico.

### 2.4 Métrica de comparação com o ESP32-S3
- `ciclos_ESP32 = latência × 240 MHz`; **MAC/ciclo efetivo** = MACs / ciclos, para ESP32 (ESP-NN OFF e ON) e para os arrays simulados (D7). Latência projetada a 50/100/200 MHz como visão secundária.
- Comparação válida só em nível de modelo inteiro (sem perfil por camada, que foi cortado; declarar).

### 2.5 Congelamento de dados
- **Data freeze (Dia 4):** nenhum número muda depois, exceto por bug comprovado, registrado em `docs/LOG.md`.
