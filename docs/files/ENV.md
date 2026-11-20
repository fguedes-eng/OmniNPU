# ENV.md — Ambiente e versões

> Tudo o que influencia o resultado deve estar aqui. O artigo cita este arquivo na Metodologia.
> Convenção: **(a preencher)** = ainda não verificado. Não preencher de memória: copiar do comando indicado.
> Última atualização: 17/11/2026.

## 1. Máquina de desenvolvimento

| Item | Valor | Como verificar |
| --- | --- | --- |
| Sistema operacional | Windows | — |
| Editor | VS Code com extensão ESP-IDF | — |
| Shell | PowerShell | — |
| Pasta de trabalho | `C:\Users\felip\Desktop\Mestrado\OmniNPU` | — |
| CPU/RAM do PC | (a preencher) | Configurações do Windows |

## 2. Hardware alvo

| Item | Valor | Fonte |
| --- | --- | --- |
| Chip | ESP32-S3 (QFN56), revisão v0.2 | `esptool flash_id` |
| CPU | 240 MHz, dual core; frequência configurada no firmware: 240 MHz (confirmada) | `esptool`; `sdkconfig` |
| PSRAM | 8 MB embutida | `esptool flash_id` |
| Flash | 16 MB | `esptool flash_id` |
| Modo USB | USB-Serial/JTAG | `esptool flash_id` |
| Porta serial | COM5 | Gerenciador de Dispositivos |
| Nome comercial da placa | (a preencher; ver etiqueta) | etiqueta da placa |
| Sensores físicos | nenhum (usa dados de datasets) | — |

## 3. Software de firmware

| Item | Valor | Como verificar |
| --- | --- | --- |
| ESP-IDF | **6.1.0** (efetiva, confirmada: cabeçalho do `sdkconfig` e `idf_path` = `C:/esp/v6.1/esp-idf` em `build/project_description.json`; `dependencies.lock` com `idf 6.1.0`). A tabela de suporte do README do `esp-tflite-micro` 1.4.3 lista até a v6.0; a 6.1 compilou e passou 20/20 de concordância (ver D10) | `person_detection/sdkconfig`; `build/project_description.json` |
| `esp-tflite-micro` (componente) | 1.4.3 | `person_detection/dependencies.lock` |
| ESP-NN | 1.5.0 | `person_detection/dependencies.lock` |
| Compilador / otimização | `-O2` (`CONFIG_COMPILER_OPTIMIZATION_PERF=y`; assertions habilitadas, nível 2) | `person_detection/sdkconfig` |
| Frequência da CPU | 240 MHz (`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ=240`, `CONFIG_ESP32S3_DEFAULT_CPU_FREQ_MHZ=240`) | `person_detection/sdkconfig` |
| Wi-Fi / Bluetooth | desligados durante as medições (confirmar) | menuconfig |
| Localização da tensor arena | SRAM interna (`ARENA_IN_PSRAM 0`) | linha `BENCH_START` (`arena_external=0`) |
| Modos de kernel (D19) | `ref`: `CONFIG_ESP_TFLITE_MICRO_USE_ESP_NN` não definido · `nn_ansi`: `...USE_ESP_NN=y` + `CONFIG_NN_ANSI_C=y` · `nn_opt`: `...USE_ESP_NN=y` + `CONFIG_NN_OPTIMIZED=y` | `person_detection/sdkconfig` |
| Tamanho da arena (medido) | `nn_opt`: `arena_bytes=163840`, `arena_used=120992` · `nn_ansi` e `ref`: `arena_bytes=102400`, `arena_used=82304` | linha `BENCH_START` |

## 4. Software de análise (PC)

| Item | Valor | Como verificar |
| --- | --- | --- |
| Python | 3.12 (`.venv` na raiz do projeto) | `python --version` |
| TensorFlow | (a preencher) | `python -c "import tensorflow as tf; print(tf.__version__)"` |
| Outras bibliotecas | numpy, pandas, matplotlib, scikit-learn, pillow | `pip freeze > requirements.txt` |
| SCALE-Sim | repositório legado `scalesim-project/scale-sim-v3`, hash `f79d7bc39a80a21fc35bc667967b76a15b311f49` (pacote `scalesim 2.0.2`); `.venv-sim` com numpy 2.5.5, pandas 3.1.1, numba 0.68.1; **patch local de 1 linha** em `scalesim/memory/double_buffered_scratchpad_mem.py` (`int(max(x))` → `int(numpy.max(x))`, por incompatibilidade com numpy 2.5; mesma semântica), salvo em `sim/numpy2.patch` | `git -C sim/scale-sim-v3 rev-parse HEAD` |

## 5. Dados e modelos

| Item | Valor |
| --- | --- |
| Modelo A (firmware) | `person_detect` original do `esp-tflite-micro` (array em `person_detect_model_data.cc`); 300.568 bytes |
| Modelo A (referência no PC) | `models/modelA/person_detect_pc.tflite` = cópia com patch só da metadata `quantized_dimension` (ver D11); pesos e operações idênticos |
| Quantização do Modelo A (entrada) | int8, scale 0,00784314, zero_point −1 (medido) |
| Quantização do Modelo A (saída) | int8, scale 0,00390625, zero_point −128 (medido) |
| Imagens de teste do A | 20 imagens do COCO val2017 (regra em D13); lista de IDs em `data/modelA_images_manifest.csv`; as imagens **não** são versionadas |
| Modelo B | CNN 1D (seed 0 de 3, escolhida pela validação); INT8 completo 36.000 bytes; FP32 102.808 bytes; protocolo em D20 |
| UCI-HAR | página UCI id 240, "Human Activity Recognition Using Smartphones" (`UCI HAR Dataset.zip`, 58,2 MB) |

## 6. Licenças e créditos

Exemplo `person_detection` e `esp-tflite-micro` (Espressif/TensorFlow, Apache 2.0) · Visual Wake Words / COCO (anotações sob licença aberta; imagens do Flickr com licenças variadas, uso local) · UCI-HAR · SCALE-Sim. (Conferir as licenças exatas antes de publicar o repositório.)
