#include "main_functions.h"
#include "modelB_data.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_log.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <esp_heap_caps.h>
#include <esp_timer.h>
#include <esp_memory_utils.h>
#include <stdio.h>
#include <string.h>
#include "esp_main.h"

#ifndef CONFIG_ESP_TFLITE_MICRO_USE_ESP_NN
#define CFG_NAME "ref"
#elif defined(CONFIG_NN_OPTIMIZED)
#define CFG_NAME "nn_opt"
#else
#define CFG_NAME "nn_ansi"
#endif

namespace {
tflite::MicroInterpreter* interpreter = nullptr;
TfLiteTensor* input = nullptr;
#if CONFIG_NN_OPTIMIZED
constexpr int kScratch = 60 * 1024;
#else
constexpr int kScratch = 0;
#endif
constexpr int kArenaSize = 100 * 1024 + kScratch;
uint8_t* arena = nullptr;
int64_t lat_us[100];
}  // namespace

void setup() {
  const tflite::Model* model = tflite::GetModel(g_modelB_data);
  arena = (uint8_t*) heap_caps_malloc(kArenaSize, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!arena) { printf("arena alloc failed\n"); return; }
  static tflite::MicroMutableOpResolver<6> r;
  r.AddConv2D(); r.AddMaxPool2D(); r.AddMean();
  r.AddFullyConnected(); r.AddReshape(); r.AddExpandDims();
  static tflite::MicroInterpreter si(model, r, arena, kArenaSize);
  interpreter = &si;
  if (interpreter->AllocateTensors() != kTfLiteOk) {
    MicroPrintf("AllocateTensors() failed");
    interpreter = nullptr;
    return;
  }
  input = interpreter->input(0);
}

void loop() {
  if (!interpreter) { vTaskDelay(pdMS_TO_TICKS(1000)); return; }
  printf("BENCH_START,%s,arena_bytes=%d,arena_used=%u,arena_external=%d,in_bytes=%d\n",
         CFG_NAME, kArenaSize, (unsigned) interpreter->arena_used_bytes(),
         (int) esp_ptr_external_ram(arena), (int) input->bytes);
  memcpy(input->data.int8, kHarWin[0], MB_WIN_LEN);
  interpreter->Invoke();  // aquecimento não medido
  vTaskDelay(1);
  for (int k = 0; k < MB_NUM_WIN; k++) {
    memcpy(input->data.int8, kHarWin[k], MB_WIN_LEN);
    int64_t t0 = esp_timer_get_time();
    TfLiteStatus st = interpreter->Invoke();
    int64_t dt = esp_timer_get_time() - t0;
    const int8_t* o = interpreter->output(0)->data.int8;
    printf("OUT,%s,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%d\n", CFG_NAME, k, kHarLabel[k],
           o[0], o[1], o[2], o[3], o[4], o[5], (long long) dt, (int) st);
    vTaskDelay(1);
  }
  memcpy(input->data.int8, kHarWin[0], MB_WIN_LEN);
  for (int w = 0; w < 10; w++) { interpreter->Invoke(); vTaskDelay(1); }
  for (int n = 0; n < 100; n++) {
    int64_t t0 = esp_timer_get_time();
    interpreter->Invoke();
    lat_us[n] = esp_timer_get_time() - t0;
    vTaskDelay(1);
  }
  for (int n = 0; n < 100; n++) printf("LAT,%s,%d,%lld\n", CFG_NAME, n, (long long) lat_us[n]);
  printf("BENCH_END,%s\n", CFG_NAME);
  vTaskDelay(pdMS_TO_TICKS(3000));
}

void run_inference(void *ptr) {}