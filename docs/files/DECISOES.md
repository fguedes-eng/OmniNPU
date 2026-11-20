# DECISOES.md — Decisões metodológicas

> Todas as decisões abaixo devem ser declaradas no artigo (Metodologia e/ou Limitações).
> **Parte A** vem do Roadmap (Seção 3.2). **Parte B** foi tomada durante a execução e é registrada com data.
> Última atualização: 17/11/2026.

## Parte A — Decisões do roadmap (simulação e comparação)

| ID | Decisão | Justificativa | Onde declarar |
| --- | --- | --- | --- |
| D1 | **Depthwise.** (a) otimista: `Channels=1, NumFilters=C` (preserva os MACs, superestima reuso); (b) pessimista: C execuções sequenciais com `Channels=1, NumFilters=1` (ciclos × C). Principal = D1a; D1b só nas configs finalistas | O mapeamento real fica entre os dois limites; reportar ambos é honesto | Metodologia + Limitações |
| D2 | **Padding.** O formato de topologia do SCALE-Sim não tem padding: informar IFMAP já com padding, `H' = (OH−1)·S + Kh` | Evita contar MACs errados; o checador de MACs pega o erro | Metodologia |
| D3 | **Conv1D** vira Conv2D com `H=1`. Se o parser recusar, usar formato MNK com `-i gemm` | Mantém a topologia fiel ao `.tflite` | Metodologia |
| D4 | **FC** = conv 1×1 (`IFMAP 1×1`, `Channels=in`, `Filters=out`) | Convenção padrão | Metodologia |
| D5 | **Escopo do simulador:** só Conv/DWConv/FC. Pooling, ativação, softmax, (de)quantização e overhead do interpretador ficam fora | O simulador não os modela | Limitações |
| D6 | **Área = nº de PEs** (proxy); SRAM fixa (64 KB por operando); INT8 (1 byte/elemento) | Simplificação; o Boutros usa eALMs | Metodologia + Limitações |
| D7 | **Clock do acelerador é suposição.** Métrica principal: **MAC/ciclo efetivo**. Latência projetada em 50/100/200 MHz como visão secundária | Evita a pergunta "por que 100 MHz?" | Resultados |
| D8 | **Batch = 1**, um frame/janela por vez, pesos já residentes | Coerente com borda | Metodologia |
| D9 | **Banda de memória** do SCALE-Sim fixa e documentada. No plano de 7 dias a análise de sensibilidade foi cortada (declarar) | A banda domina *stalls* | Metodologia + Limitações |

> Nota: o Plano de 7 Dias cita "D1–D8"; o Roadmap lista também a D9. Declarar as nove.

## Parte B — Decisões tomadas na execução

### D10 — ESP-IDF v5.4.1 (17/11/2026)
- **Decisão:** usar a v5.4.1 e não a v6.1.
- **Motivo:** a tabela de compatibilidade do `esp-tflite-micro` consultada marca as séries 5.4, 5.5 e 6.0 como suportadas; a 6.1 não foi confirmada. Com prazo de uma semana, reduzir risco de build.
- **Declarar em:** Metodologia (plataforma) e `ENV.md`.

### D11 — Patch de metadata só no modelo de referência do PC (17/11/2026)
- **Decisão:** o `person_detect.tflite` original não abre no TFLite atual do PC (erro de `quantized_dimension` nos tensores de 1 dimensão). Foi criada uma cópia (`person_detect_pc.tflite`) em que só esse campo é zerado nos tensores afetados. Pesos e operações não mudam. O **firmware usa o modelo original**.
- **Declarar em:** Metodologia (validação "ESP32 = PC").

### D12 — Kernels de referência no PC (17/11/2026)
- **Decisão:** a referência do PC usa `BUILTIN_REF` (sem XNNPACK), para que as saídas int8 sejam comparáveis bit a bit com o TFLite Micro.
- **Declarar em:** Metodologia.

### D13 — Seleção das 20 imagens do Modelo A (17/11/2026)
- **Regra:** COCO val2017; positivas = maior caixa de pessoa ≥ 15% da área da imagem **e** ≥ 10 dos 17 keypoints visíveis (anotações de keypoints); negativas = nenhuma anotação de pessoa; 10 + 10; sorteio com semente 42; exclusões manuais listadas abaixo.
- **Exclusões manuais (coco_id e motivo):** (a preencher; vazio se nenhuma). Houve uma imagem "só uma mão" na primeira versão do filtro, que motivou o filtro de keypoints.
- **Natureza:** amostra didática, **não** estatística. Não serve para afirmar acurácia do modelo. O experimento valida **concordância ESP32 × PC**, não acurácia.
- **Reprodução:** `tools/pick_coco_images.py`; lista de IDs em `data/modelA_images_manifest.csv`. As imagens não são versionadas.
- **Declarar em:** Metodologia.

### D14 — Pré-processamento (17/11/2026)
- **Decisão:** imagem em tons de cinza, recorte quadrado central, redimensionada para 96×96 (Lanczos), `int8 = uint8 − 128`. Os **mesmos bytes** vão para o PC e para o ESP32; portanto a diferença de pré-processamento entre câmera e PC não entra na comparação.
- **Declarar em:** Metodologia.

### D15 — Tensor arena na SRAM interna (17/11/2026)
- **Decisão:** `ARENA_IN_PSRAM = 0`. O exemplo original prefere PSRAM; a Espressif mede em RAM interna. Variante com PSRAM é opcional e, se feita, rotulada.
- **Registrar em todo CSV:** onde a arena estava (`arena_external` no `BENCH_START`).
- **Declarar em:** Metodologia (plataforma) e Discussão.

### D16 — Desenho da bancada de latência (17/11/2026)
- **Decisão:** (1) uma execução por imagem, nas 20 imagens, para concordância e tempo individual; (2) latência: 10 aquecimentos + 100 execuções em **uma** imagem (o tempo de uma CNN de entrada fixa não depende dos valores de pixel). Sem `printf` dentro da região medida; `vTaskDelay(1)` entre execuções, fora da região medida, para não disparar o watchdog (sem ESP-NN cada inferência leva ~2 s).
- **Medir em dois modos:** ESP-NN OFF e ON, mesma versão, frequência, arena e entradas.
- **Relatar:** média, mediana, desvio, mínimo, máximo (e p95 quando aplicável).
- **Declarar em:** Metodologia (protocolo de medição).

### D17 — Detecção de queda é narrativa (17/11/2026)
- **Decisão:** nenhum modelo do projeto detecta queda. O Modelo A detecta pessoa; o Modelo B reconhece 6 atividades (UCI-HAR não tem classe de queda). A fusão "pessoa deitada + aceleração brusca" descreve o SmartCare e fica como **trabalho futuro**: não há dataset com imagem e IMU pareados para treinar ou validar uma rede de fusão.
- **Opcional (só se sobrar tempo no Dia 7, ≤ 1 h):** regra simples no firmware, "A = pessoa **e** B = LAYING → candidato a queda", só como ilustração no vídeo, sem acurácia reportada e chamada de "postura deitada", não de "queda".
- **Declarar em:** Introdução, Discussão/Limitações e Conclusão.

### D18 — Nome do cenário (17/11/2026)
- **Decisão:** o cenário se chama **SmartCare** (antes: CuidaLar). Usar só esse nome no artigo, nos slides e no repositório.

### D19 — Três modos de kernel no baseline do ESP32-S3 (17/11/2026)
- **Decisão:** o Modelo A é medido em três modos, todos com a mesma versão, `-O2`, arena na SRAM interna e as mesmas entradas:
  - `ref`: ESP-NN totalmente desligado, kernels de referência do TFLite Micro (`CONFIG_ESP_TFLITE_MICRO_USE_ESP_NN` não definido);
  - `nn_ansi`: ESP-NN ligado com as rotinas em C (`CONFIG_NN_ANSI_C=y`);
  - `nn_opt`: ESP-NN otimizado para o S3 (`CONFIG_NN_OPTIMIZED=y`).
- **Motivo:** o "OFF" do menuconfig (`NN_ANSI_C`) mantém o ESP-NN; não é o "sem ESP-NN" da Espressif. Com dois modos só, o artigo atribuiria ao ESP-NN um efeito que vem de duas camadas (algoritmo em C e instruções do S3).
- **Resultados medidos (100 execuções, 20/20 de concordância bit a bit com o PC em todos):** `nn_opt` 49,597 ms · `nn_ansi` 437,074 ms · `ref` 3334,768 ms.
- **Desvio frente à Espressif (alvo de validação, não resultado):** `nn_opt` 8% abaixo dos 54 ms; `ref` 45% acima dos 2300 ms. Hipóteses testadas e descartadas: nível de otimização do compilador (`-O2` confirmado) e localização da arena (SRAM interna). Frequência da CPU a confirmar no `sdkconfig`. Causa do desvio no `ref` **não identificada**: declarar o desvio e usar só números medidos.
- **Declarar em:** Metodologia (plataforma e protocolo) e Resultados (Tabela T3, figura F2).
