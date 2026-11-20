# LOG.md — Estado do projeto OmniNPU / SmartCare

> **Arquivo de passagem entre chats.** Qualquer assistente que assuma o projeto deve ler este arquivo inteiro antes de responder.
> Última atualização: 17/11/2026 (sessão 1, noite). Quem atualiza: o usuário cola aqui o "bloco de atualização" que o assistente entrega ao fim de cada iteração.

---

## 0. Como o assistente deve usar este arquivo

1. Leia tudo antes de responder. Não peça de novo o que já está aqui.
2. Siga a **seção 2** (como interagir). É parte do pedido do usuário, não um detalhe de estilo.
3. Não repita passos já concluídos (seção 3). Retome do **passo atual**.
4. Ao fim de cada iteração, entregue um **BLOCO DE ATUALIZAÇÃO** curto (o que mudou, números medidos, decisões, próximo passo) para o usuário colar na seção 8. Se o estado mudou, diga qual linha da seção 3 editar.
5. **Nunca invente número.** Tudo é rotulado como *medido*, *simulado* ou *da literatura*.

---

## 1. O projeto em poucas linhas

- **Disciplina:** IA376 (mestrado, Unicamp/FEEC). Seminário intermediário já feito. Entrega final nesta semana: artigo IEEE/ACM + apresentação (15–25 min) + demo + repositório.
- **Pergunta de pesquisa:** em um nó de borda multissensorial, vale mais **uma NPU genérica** que atende dois sensores ou **duas NPUs especializadas**, uma por sensor?
- **Cenário (narrativa):** **SmartCare** — cuidado de idosos em casa, com câmera + acelerômetro, processamento local, alertas à nuvem. (Nome antigo: CuidaLar; foi renomeado.)
- **Modelo A (visão):** `person_detection` do `esp-tflite-micro` (MobileNetV1 α=0,25, 96×96×1, INT8, 300.568 bytes). Pronto e validado.
- **Modelo B (movimento):** CNN 1D treinada pelo usuário no UCI-HAR (6 classes de atividade, janelas 128×6), quantizada em INT8.
- **Etapa 1 (hardware real):** ESP32-S3: latência e memória dos modelos, ESP-NN **OFF/ON**, quantização FP32 vs INT8 do Modelo B.
- **Etapa 2 (simulação):** SCALE-Sim: varredura de arrays de PEs com orçamento igual (iso-PE) e regras pré-registradas; **genérico vs. especializado**; MAC/ciclo efetivo; redução de dados (analítica).
- **Limitações assumidas:** sem sensores físicos (usa datasets); NPU simulada, não em FPGA; sem teste real de troca de modelos nem de concorrência entre sensores.
- **Queda de idoso:** existe **só na narrativa**. Nenhum modelo detecta queda (o A detecta pessoa; o B reconhece atividade, e o UCI-HAR não tem classe de queda). A fusão "pessoa deitada + aceleração brusca" é trabalho futuro. Ver D17.
- **Pesos da nota (planilha do Classroom, complementa o edital):** Execução prática 3,0 · Análise de resultados 2,0 · Técnicas de borda 1,5 · Slides 1,5 · Artigo 1,5 · Repositório 0,5. Prioridade: demo funcionando e análise honesta.
- **Documentos-guia:** `OmniNPU — Plano de 7 Dias.md` (cronograma vigente, ≈35 h) e `OmniNPU — Roadmap da Entrega Final.md` (continuam valendo a Seção 2 de correções, a 3.2 de decisões D1–D9 e a 6.4 de banco de perguntas).

---

## 2. Como interagir com o usuário

O usuário trabalha em **dois chats em paralelo**. Quem assumir deve se comportar de forma consistente com o chat anterior:

- **Idioma:** português do Brasil. Tom caloroso, direto, sem enrolação.
- **Ritmo (pedido explícito do usuário): passos em blocos pequenos.** Entregue **um passo, ou poucos passos relacionados, por mensagem** e espere o resultado. O usuário já pediu "calma" quando recebeu muitos passos de uma vez. Não despeje o plano inteiro.
- **Formato de cada passo:** o que fazer, o comando exato, **o que deve aparecer**, e **o que fazer se não aparecer**. Diga **em qual terminal** rodar (terminal do ESP-IDF ou terminal normal com `.venv`).
- **Para que serve cada passo (pedido explícito do usuário):** todo passo começa com 1 ou 2 linhas dizendo **o que ele faz e como se liga ao objetivo do projeto** (qual medição, tabela, figura ou decisão do artigo ele alimenta). Passo sem essa explicação não deve ser entregue.
- **Contexto do usuário:** ele esquece detalhes do projeto entre sessões. Explique o "porquê" quando ele pedir, como se ele não lembrasse. Ele é engenheiro, mas está começando em hardware e em ESP-IDF.
- **Ambiente:** Windows, VS Code com a extensão ESP-IDF, PowerShell. Use comandos do PowerShell e comandos da paleta do VS Code (Ctrl+Shift+P).
- **No fim de cada mensagem:** diga **exatamente o que o usuário deve mandar de volta** (saída de comando, arquivo, print).
- **Honestidade técnica:** corrija seus próprios erros às claras (já aconteceu com os parâmetros de quantização da entrada do Modelo A). Discorde com gentileza quando algo não se sustenta (ex.: afirmar detecção de queda). Verifique versões, nomes de opções e APIs antes de afirmar; se não tiver certeza, diga.
- **Perguntas:** no máximo uma por mensagem, a que desbloqueia o próximo passo.
- **Cadência de edição (pedido do usuário, gasta tokens):** o `LOG` (este arquivo e o registro do projeto na memória) é atualizado **a cada duas mensagens** do usuário; `README`, `ENV`, `DECISOES` e `PROTOCOLO` só são editados quando a mudança justificar.
- **Memória do sistema:** o assistente mantém o arquivo de memória do OmniNPU atualizado a cada iteração (preferência do usuário). Não precisa avisar que salvou.
- **Código:** entregue pronto para colar, com o caminho do arquivo. Para edições em arquivos existentes, mostre "trecho antigo → trecho novo".

---

## 3. Estado atual

### 3.1 Concluído

- [x] Plano de 7 dias e roadmap lidos; critérios de avaliação (edital + planilha) mapeados.
- [x] **ESP-IDF 5.4.1 e 6.1** instaladas via extensão do VS Code. **O `person_detection` foi configurado e compilado com a 6.1.0** (confirmado no `sdkconfig` e em `project_description.json`); ver D10 revisada.
- [x] **`hello_world`** compilado, gravado e rodando no ESP32-S3 (cabo, driver, porta e toolchain validados).
- [x] **Placa** identificada: ESP32-S3 (QFN56, rev v0.2), 240 MHz dual core, **PSRAM 8 MB**, **flash 16 MB**, USB-Serial/JTAG, porta **COM5**.
- [x] **`person_detection`** criado em `OmniNPU\person_detection`, compilado e gravado. O monitor repete "Camera capture failed" (esperado: a placa não tem câmera).
- [x] **Ambiente Python:** `.venv` com **Python 3.12** e TensorFlow, em `OmniNPU\.venv`.
- [x] **Modelo A extraído** do `.cc` para `models/modelA/person_detect.tflite` (`tools/extract_model.py`).
- [x] **Patch de metadata** só para o PC: `models/modelA/person_detect_pc.tflite` (`tools/fix_quant_dim.py`), porque o TFLite moderno recusa o `quantized_dimension` original (ver D11). O firmware usa o modelo original.
- [x] **Parâmetros do Modelo A (medidos no PC):** entrada `[1,96,96,1]` int8, scale 0,00784314, zero_point −1; saída `[1,2]` int8, scale 0,00390625, zero_point −128. Pré-processamento: `int8 = uint8 − 128`.
- [x] **COCO val2017** baixado em `data/coco/`. **20 imagens** selecionadas (10 `person`, 10 `noperson`) por `tools/pick_coco_images.py` (regra em D13). Manifesto em `data/modelA_images_manifest.csv`.
- [x] **Referência no PC:** `tools/make_modelA_images.py` gerou `generated/test_images.h` e `results/e1_expected_pc.csv`. Resultado: **19/20 coerentes com o rótulo**; `noperson_07` foi previsto como pessoa (falso positivo do modelo, ~69%). As duas saídas somam zero em todas as imagens (esperado do softmax).
- [x] **Medição ESP-NN ON (medido, 240 MHz, arena na SRAM interna):** concordância bit a bit com o PC **20/20**; latência **49,597 ms** em média (mediana 49,599; desvio 0,0039; min 49,592; max 49,603; 100 execuções); `arena_bytes=163840`, `arena_used=120992`, `arena_external=0`. Plausível frente ao alvo da Espressif (≈54 ms). Arquivos: `results/raw_espnn_on.log`, `results/e1_modelA_espnn_on.csv`. `tools/check_modelA.py` criado e funcionando.
- [x] **Medição ESP-NN ANSI C (medido, mesmas condições):** 20/20 de concordância bit a bit com o PC (`check_modelA.py`); latência ≈ **437,074 ms** (100 execuções, variação de ~6 µs); `arena_bytes=102400`, `arena_used=82304`, `arena_external=0`. **Atenção: este NÃO é o "sem ESP-NN" da Espressif** (2300 ms), ver seção 6. Log colado pelo usuário com rótulo `espnn_off`; salvar como `results/raw_nn_ansi.log`.
- [x] **Medição `ref` (sem ESP-NN, kernels de referência do TFLM; medido, mesmas condições):** saídas das 20 imagens idênticas às do PC; latência ≈ **3334,77 ms** (100 execuções, variação de ~15 µs); `arena_bytes=102400`, `arena_used=82304`, `arena_external=0`. **45% acima** dos 2300 ms da Espressif (limite do protocolo: 30%): em investigação (nível de otimização do compilador). Dados do 1º bloco válidos; o watchdog disparou a partir do 2º bloco (ver seção 6).
- [x] **Otimização do compilador confirmada:** `CONFIG_COMPILER_OPTIMIZATION_PERF=y` (`-O2`). Desfecho do `ref`: o desvio de 45% frente à Espressif **não** vem da otimização; causa não identificada, será declarada (D19). Os **três modos do Modelo A estão medidos**: `nn_opt` 49,597 ms · `nn_ansi` 437,074 ms · `ref` 3334,768 ms (todos 20/20).
- [x] **Versões coletadas (ver `ENV.md`):** CPU a 240 MHz (confirmado no `sdkconfig`); `esp-tflite-micro` 1.4.3; ESP-NN 1.5.0; modelo A com 300.568 bytes. **Versão do ESP-IDF resolvida:** o projeto foi de fato compilado com a **6.1.0**, e não com a 5.4.1 da decisão original. Detalhes e decisão proposta em D10.
- [x] **D10 confirmada pelo usuário:** seguir com ESP-IDF 6.1.0. **Logs e CSVs renomeados** para `nn_opt`, `nn_ansi`, `ref` em `results/`.
- [x] **Modelo B no PC (medido):** UCI-HAR, janelas 128×6 (`total_acc_xyz` + `body_gyro_xyz`), split oficial por sujeito (7352 treino / 2947 teste; 21/9 sujeitos), normalização com estatísticas do treino. CNN 1D do plano, 24.038 parâmetros. 3 seeds, acurácia de teste 88,39 / 87,95 / 83,41% (média 86,59%; desvio populacional 2,25 pp, amostral ≈2,76 pp); modelo salvo = seed 0, escolhido pela validação (3 sujeitos do treino). Confusões principais: sentado↔em pé e descer escada→andar; LAYING 537/537. **FP32 88,39% (100,4 KB) → INT8 88,36% (35,2 KB), Δ = −0,03 pp (1 janela)**; INT8 completo com 300 janelas representativas; entrada int8 scale 0,0785 zp −3; saída scale 0,3072 zp 20. Operadores listados (a reconfirmar sem delegate XNNPACK): CONV_2D, EXPAND_DIMS, FULLY_CONNECTED, MAX_POOL_2D, MEAN, RESHAPE. 100 janelas de teste estratificadas: acerto INT8 no PC 90%. Arquivos: `models/modelB/`, `results/e2_train.csv`, `e2_confusion.csv`, `e2_pc.csv`, `e2_expected_pc.csv`, `generated/modelB_data.h`.
- [x] **Modelo B no ESP32-S3 (medido, 100 janelas, 100 execuções, arena SRAM interna):** INT8 `nn_opt` **4,871 ms** (`arena_used` 19.552 B) · `nn_ansi` **48,759 ms** (11.216 B) · `ref` **475,658 ms** (11.216 B); 100/100 bit a bit com o PC nos três; acerto on-device 90/100. FP32 **113,098 ms** (`arena_used` 34.924 B; modelo 102.808 B; build `nn_opt`); argmax 100/100 igual ao PC, maior diferença de saída 3,83e-6; acerto 89/100 (= PC FP32). INT8 é 23,2× mais rápido que FP32 e 2,86× menor. Razões INT8: `ref`/`nn_opt` 97,7×; `nn_ansi`/`nn_opt` 10,0×. **Dia 2 fechado**; protocolo formalizado em D20.
- [x] **SCALE-Sim instalado** em `sim/scale-sim-v3` (repositório legado `scalesim-project/scale-sim-v3`; hash `f79d7bc39a80a21fc35bc667967b76a15b311f49`; pacote `scalesim 2.0.2`) no venv separado `.venv-sim` (Python 3.12, numpy 2.5.5, pandas 3.1.1, numba 0.68.1). Git instalado (2.44.0).
- [x] **Topologias geradas** por `tools/make_topology.py` a partir dos `.tflite`: `sim/topologies/modelB.csv` (4 camadas, **1.045.120 MACs**, igual ao cálculo à mão) e `modelA.csv` (usuário confirmou "16b deu certo"; esperado 28 camadas e 7.157.888 MACs).
- [x] **Teste de fumaça do SCALE-Sim OK** (Modelo B, 32×32, `ws`, banda calculada): patch de 1 linha aplicado (`sim/numpy2.patch`), 3 relatórios gerados; ciclos 217+1519+1451+189 = 3376 (6891 com prefetch), ≈310 MAC/ciclo; camada densa com 0,2% de utilização. A mensagem "A sintaxe do comando está incorreta" (shell do Linux ao salvar traces) é inofensiva. **Decisões de protocolo (em `PROTOCOLO.md` Parte 2):** banda fixa de 10 palavras/ciclo (`InterfaceBandwidth: USER`); `cycles` = soma da coluna `Total Cycles` do `COMPUTE_REPORT` (prefetch como visão secundária).
- [x] **Firmware editado** (`person_detection/main/main_functions.cc`): includes + `ARENA_IN_PSRAM` + `CFG_NAME`; arena na SRAM interna; câmera removida do `setup()`; `loop()` substituído por `run_benchmark()`. Header copiado para `person_detection/main/test_images.h`. Compilado, gravado e validado no modo ON.

### 3.2 PASSO ATUAL 👉 Dia 3, sweep do SCALE-Sim (3 passos em lote)

**Por que:** a Etapa 2 (genérico vs. especializado) depende do sweep: 2 orçamentos de PEs × 3 formas × 3 dataflows × 2 modelos = 36 execuções, com regras congeladas antes de rodar.

1. **Passo 18:** criar `sim/run_sweep.py`, substituir `docs/PROTOCOLO.md` e `docs/ENV.md` pelas versões novas e rodar `python sim\run_sweep.py freeze` (carimbo em `results/e6_freeze.txt`). ← **estamos aqui**
2. **Passo 19:** `python sim\run_sweep.py repro` (mesma config duas vezes = resultado idêntico) e `python sim\run_sweep.py B` (18 execuções, checagens automáticas).
3. **Passo 20:** `python sim\run_sweep.py A` (18 execuções, demorado; retoma de onde parou) → `results/e6_sweep.csv` com 36 linhas.

Depois: análise genérico vs. especializado (T6, T7, F3, F5), MAC/ciclo comparado ao ESP32-S3, D1b nas finalistas do A, tabela T8 analítica.

### 3.3 Próximos passos (resumo do Plano de 7 Dias)

- **Dia 2:** Modelo B no UCI-HAR (split por sujeito, 3 seeds se rápido), quantização INT8, FP32 vs INT8 no PC, firmware do B no ESP32-S3 (acurácia on-device, concordância, latência, arena). Saída: Tabela T4.
- **Dia 3:** topologias dos modelos (D1a, D2), checagem de MACs, smoke test do SCALE-Sim, **congelar `docs/PROTOCOLO.md` antes de rodar**, `run_sweep.py` com 36 execuções, checagens automáticas, tabela T8 analítica.
- **Dia 4:** `make_tables.py` (T6, T7), figuras F2/F3/F5, D1b nas finalistas, comparação MAC/ciclo, **data freeze**.
- **Dia 5–6:** artigo (Metodologia, Resultados, Discussão, Introdução, Resumo, Conclusão), repositório com tag `v1.0`, rascunho de slides.
- **Dia 7:** slides finais, vídeo da demo (~2 min), dois ensaios cronometrados, banco de perguntas, exportar PDFs.
- **Se o tempo apertar:** Corte Nível 2 (Seção 7 do plano). **Nunca cortar:** Modelo A no hardware (ESP-NN OFF/ON), quantização do B, genérico vs. especializado, limitações, tag do repositório, vídeo de backup.

### 3.4 Pendências abertas

- [ ] **Horas por dia disponíveis e data da apresentação/entrega do artigo** (o usuário ainda não informou; calibra o cronograma).
- [ ] **E-mail ao professor:** limite de páginas, idioma, template, formato do repositório, ordem apresentação × envio do artigo.
- [ ] Confirmar se alguma imagem foi excluída manualmente (`EXCLUDE` em `pick_coco_images.py`) e registrar os `coco_id` e o motivo.
- [ ] Garantir que qualquer nova pasta de projeto use o **ESP-IDF 6.1.0** (conferir o ESP-IDF selecionado ao abrir cada pasta). D10 já confirmada.
- [ ] Preencher em `docs/ENV.md`: versão do TensorFlow e hash do SCALE-Sim. (Já confirmados: `-O2`, 240 MHz, `esp-tflite-micro` 1.4.3, ESP-NN 1.5.0.)
- [ ] Verificar no artigo do Boutros o tempo de geração de bitstream (slide diz 230–240 min; o roadmap dizia 230–340 min; o usuário acha que foi erro pontual).
- [ ] Citar o SENSEI corretamente: **COINS 2025** (DOI 10.1109/COINS65080.2025.11125738), não ICM.

---

## 4. Ambiente (resumo; detalhes em `docs/ENV.md`)

Windows · VS Code + extensão ESP-IDF · ESP-IDF **6.1.0** (efetivo; ver D10) · Python 3.12 (`.venv` em `OmniNPU`) · TensorFlow (versão a registrar) · placa ESP32-S3 (8 MB PSRAM, 16 MB flash) em COM5 · pasta de trabalho `C:\Users\felip\Desktop\Mestrado\OmniNPU`.

---

## 5. Decisões em vigor (resumo; detalhes em `docs/DECISOES.md`)

D1a depthwise otimista (D1b só nas finalistas) · D2 padding no IFMAP · D5 simulador só Conv/DWConv/FC · D6 área = nº de PEs, SRAM 64 KB, INT8 · D7 métrica independente de clock (MAC/ciclo) · D8 batch = 1 · D9 banda fixa · **D10** ESP-IDF 6.1.0 (revisada e confirmada) · **D11** patch de metadata só no modelo do PC · **D12** kernels de referência no PC · **D13** regra das 20 imagens · **D14** pré-processamento `uint8−128` · **D15** arena na SRAM interna · **D16** desenho da bancada de latência · **D17** queda só como narrativa · **D18** nome SmartCare.

---

## 6. Armadilhas já encontradas (não repetir)

- **`quantized_dimension` inválido:** o TFLite do PC recusa o `person_detect.tflite` original (erro "must be in range [0, 1). Was 3"). Corrigido só na cópia do PC.
- **Parâmetros de entrada do Modelo A:** são scale 0,00784 e zero_point −1 (e não 0,0039 / −128, como foi dito por engano antes).
- **XNNPACK no PC:** o interpretador do TF usa kernels otimizados por padrão. Para comparar com o chip, usar `BUILTIN_REF`.
- **Arena preferindo PSRAM:** o exemplo original aloca a arena na PSRAM quando existe. Isso distorce a latência frente aos números da Espressif (medidos em RAM interna). Fixada na SRAM interna.
- **Sem ESP-NN, uma inferência leva ~2,3 s.** Por isso a bancada usa 1 execução por imagem + 100 execuções em uma imagem, com `vTaskDelay(1)` entre execuções (fora da região medida) para não disparar o watchdog.
- **Nome da chave do ESP-NN:** neste código é `CONFIG_NN_OPTIMIZED`. Confirmar sempre no `sdkconfig`, pois os nomes variam entre versões.
- **"OFF" ambíguo:** `CONFIG_NN_ANSI_C` ≠ "sem ESP-NN". Medido: ANSI C ≈437 ms; Espressif (kernels de referência) ≈2300 ms. Declarar no artigo exatamente qual modo cada número representa.
- **Watchdog no modo `ref`:** cada inferência leva ~3,3 s; no início da Parte 1 há um aquecimento e a primeira medição sem `vTaskDelay`, então o IDLE fica ~6,7 s sem rodar (limite do TWDT: 5 s). Disparou a partir do 2º bloco. Correção: `vTaskDelay(1);` após o aquecimento (fora da região medida).
- **Versão do ESP-IDF pode diferir entre workspaces:** a extensão do VS Code guarda a escolha do ESP-IDF por workspace. Conferir sempre o cabeçalho do `sdkconfig` e `idf_ver`, não só `idf.py --version` de outro terminal.
- **Imagem "só uma mão":** o filtro por tamanho de caixa deixava passar. Corrigido com filtro de ≥10 keypoints (D13).

---

## 7. Regras de integridade (não negociáveis)

- Nunca preencher número que não foi medido ou simulado. Falhou? Declare como limitação.
- Rotular sempre: **medido** / **simulado** / **da literatura**.
- Modelo B = **reconhecimento de atividade (6 classes)**, não detecção de queda.
- Os números da Espressif são **alvo de validação**, nunca resultado do projeto.

---

## 8. Diário de sessões (acrescentar no fim; não apagar entradas)

### 2026-11-17 — sessão 1
- Contexto lido; criados `README.md`, `docs/LOG.md`, `docs/ENV.md`, `docs/DECISOES.md`, `docs/PROTOCOLO.md`, `.gitignore`.
- ESP-IDF v5.4.1 + VS Code funcionando; `hello_world` OK; placa identificada (ver 3.1).
- `person_detection` compilado/gravado; loop de erro de câmera esperado.
- Modelo A extraído; patch de metadata; parâmetros de quantização medidos no PC.
- 20 imagens COCO selecionadas; referência no PC: 19/20 coerentes; `noperson_07` falso positivo.
- `main_functions.cc` editado (bancada); **próximo: compilar e rodar (3.2, passo 1)**.
- Modo ESP-NN ON medido: 20/20 de concordância, 49,597 ms de média (ver 3.1). `tools/check_modelA.py` criado.
- Nova regra de interação: cada passo explica para que serve no objetivo do projeto (seção 2).
- **Próximo: medir o modo ESP-NN OFF (3.2).**
- Modo "OFF" (`NN_ANSI_C`) medido: ≈437,074 ms; saídas iguais às do modo ON. Desvio de 81% frente aos 2300 ms da Espressif: investigado no README do componente v1.4.3; o "sem ESP-NN" deles usa kernels de referência do TFLM. Descoberta: existem três modos, não dois.
- **Próximo: salvar o log, rodar o check e descobrir os símbolos do `sdkconfig` (3.2, passos 1 e 2).**
- `sdkconfig` verificado: `CONFIG_NN_ANSI_C=y` e `CONFIG_ESP_TFLITE_MICRO_USE_ESP_NN=y` (hipótese dos três modos confirmada). **Próximo: modo `ref` (3.2, passo 3).**
- Modo `ref` medido: ≈3334,77 ms (45% acima da Espressif); saídas iguais às do PC; watchdog disparou no 2º bloco (causa provável identificada). **Próximo: conferir o nível de otimização do compilador (3.2, passo 2).**
- Otimização do compilador conferida: `-O2` (PERF). Desvio do `ref` frente à Espressif sem causa identificada; será declarado. `check_modelA.py`: `ref` 20/20 (3334,768 ms) e `nn_ansi` 20/20 (437,074 ms). **D19 formalizada** em `DECISOES.md` e `PROTOCOLO.md`; `ENV.md` atualizado. **Próximo: coletar versões e tamanhos (3.2, passo 1).**
- Coletados: CPU 240 MHz, `esp-tflite-micro` 1.4.3, ESP-NN 1.5.0, modelo A com 300.568 bytes. `dependencies.lock` registra `idf 6.1.0` (D10 dizia 5.4.1). **Próximo: confirmar a versão efetiva do ESP-IDF (3.2, passo 1).**
- Versão efetiva do ESP-IDF confirmada: **6.1.0** (`sdkconfig` e `project_description.json`). D10 revisada em `DECISOES.md`; `ENV.md` e `README.md` atualizados. **Próximo: usuário confirma seguir com a 6.1.0 (3.2, passo 1).**
- D10 confirmada (ESP-IDF 6.1.0). Logs e CSVs renomeados para `nn_opt`, `nn_ansi`, `ref`. Cadência de edição combinada (LOG a cada duas mensagens; demais .md só quando justificar). **Próximo: firmware em ordem (3.2, passo 1).**
- Firmware do Modelo A assumido em ordem (`nn_opt`, `vTaskDelay(1)`). Git adiado. Enviados 4 passos em lote do Modelo B no PC (download, preparo, treino, quantização). **Próximo: resultados dos passos 1 a 4 (3.2).**
- Modelo B treinado e quantizado no PC (FP32 88,39% → INT8 88,36%, 35,2 KB). Gerados `generated/modelB_data.h` e `results/e2_expected_pc.csv`. **Próximo: firmware do Modelo B (3.2).**
- Dia 2 fechado: Modelo B no chip em INT8 (3 modos) e FP32, tudo validado contra o PC (ver 3.1 e D20). **Próximo: instalar o SCALE-Sim e gerar as topologias (3.2, passos 1 e 2).**
- SCALE-Sim instalado (hash `f79d7bc`), topologias A e B geradas (B = 1.045.120 MACs, igual ao cálculo à mão). Teste de fumaça: erro de layout (rodar de dentro de `sim\scale-sim-v3`) e incompatibilidade com numpy 2.5.5 (patch de 1 linha proposto). **Próximo: aplicar o patch e repetir o teste (3.2, passo 1).**
- Teste de fumaça do SCALE-Sim OK após o patch. Banda fixa (10 palavras/ciclo) e métrica `cycles` definidas no `PROTOCOLO.md`; `ENV.md` com hash e patch. **Próximo: passos 18 a 20 do sweep (3.2).**
E6 — Investigação da métrica Total Cycles (incl. prefetch)

- A coluna cycles_prefetch é coletada diretamente do COMPUTE_REPORT.csv.
- No SCALE-Sim, corresponde à variável overall_cycles.
- overall_cycles = ofmap_dram_stop_cycle -
  min(ifmap_dram_start_cycle, filter_dram_start_cycle).
- Os limites são obtidos dos timestamps da matriz de traces dos buffers DRAM.
- A coluna cycles corresponde a total_cycles, obtido por
  memory_system.get_total_compute_cycles().
- Stall Cycles é uma métrica independente.
- Portanto, cycles_prefetch - cycles não deve ser interpretado
  automaticamente como ciclos de stall ou penalidade isolada de prefetch.
- Manter o nome original da coluna no CSV para rastreabilidade.