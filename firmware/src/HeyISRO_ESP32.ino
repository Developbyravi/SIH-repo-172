#include <Arduino.h>
#include "ESP_I2S.h"

#define I2S_BCLK 5
#define I2S_WS   6
#define I2S_DIN 4

I2SClass I2S;

#define SAMPLE_RATE 16000
#define NUM_SAMPLES 16000

int16_t *audioBuffer = nullptr;

void setup() {

  Serial.begin(115200);
  delay(2000);

  Serial.println();
  Serial.println("================================");
  Serial.println("ESP32-S3 + INMP441 TEST");
  Serial.println("================================");

  // -------------------------------
  // PSRAM TEST
  // -------------------------------

  Serial.println("Checking PSRAM...");

  if (!psramFound()) {
    Serial.println("ERROR: PSRAM NOT FOUND");
    while (true) {
      delay(1000);
    }
  }

  Serial.println("PSRAM OK");

  Serial.print("PSRAM size: ");
  Serial.print(ESP.getPsramSize() / 1024);
  Serial.println(" KB");

  // -------------------------------
  // AUDIO BUFFER
  // -------------------------------

  Serial.println();
  Serial.println("Allocating audio buffer...");

  audioBuffer = (int16_t *)ps_malloc(
      NUM_SAMPLES * sizeof(int16_t)
  );

  if (audioBuffer == nullptr) {
    Serial.println("ERROR: Audio buffer allocation failed");
    while (true) {
      delay(1000);
    }
  }

  Serial.println("Audio buffer allocated");

  // -------------------------------
  // I2S
  // -------------------------------

  Serial.println();
  Serial.println("Starting I2S...");

  I2S.setPins(
    I2S_BCLK,
    I2S_WS,
    -1,
    I2S_DIN,
    -1
  );

  bool result = I2S.begin(
    I2S_MODE_STD,
    SAMPLE_RATE,
    I2S_DATA_BIT_WIDTH_32BIT,
    I2S_SLOT_MODE_STEREO
  );

  if (!result) {
    Serial.println("ERROR: I2S initialization failed");

    while (true) {
      delay(1000);
    }
  }

  Serial.println("I2S initialized successfully");

  Serial.println();
  Serial.println("================================");
  Serial.println("READY");
  Serial.println("================================");
}

void loop() {

  Serial.println();
  Serial.println("Recording 1 second...");

  // Temporary raw buffer
  int32_t *rawBuffer =
      (int32_t *)ps_malloc(
        NUM_SAMPLES * sizeof(int32_t)
      );

  if (rawBuffer == nullptr) {
    Serial.println("ERROR: Raw buffer allocation failed");
    delay(2000);
    return;
  }

  memset(
    rawBuffer,
    0,
    NUM_SAMPLES * sizeof(int32_t)
  );

  // -------------------------------
  // CAPTURE
  // -------------------------------

  size_t bytesRead = I2S.readBytes(
    (char *)rawBuffer,
    NUM_SAMPLES * sizeof(int32_t)
  );

  int samplesRead =
      bytesRead / sizeof(int32_t);

  Serial.print("Bytes read: ");
  Serial.println(bytesRead);

  Serial.print("Samples read: ");
  Serial.println(samplesRead);

  // -------------------------------
  // CONVERT
  // -------------------------------

  int16_t minValue = 32767;
  int16_t maxValue = -32768;

  double sum = 0;

  for (int i = 0; i < NUM_SAMPLES; i++) {

    int32_t sample32 =
        rawBuffer[i];

    int32_t sample16 =
        sample32 >> 16;

    if (sample16 > 32767)
      sample16 = 32767;

    if (sample16 < -32768)
      sample16 = -32768;

    audioBuffer[i] =
        (int16_t)sample16;

    if (audioBuffer[i] < minValue)
      minValue = audioBuffer[i];

    if (audioBuffer[i] > maxValue)
      maxValue = audioBuffer[i];

    sum += audioBuffer[i];
  }

  free(rawBuffer);

  // -------------------------------
  // STATISTICS
  // -------------------------------

  float mean =
      sum / NUM_SAMPLES;

  Serial.println();
  Serial.println("AUDIO RESULTS");
  Serial.println("----------------------------");

  Serial.print("Min: ");
  Serial.println(minValue);

  Serial.print("Max: ");
  Serial.println(maxValue);

  Serial.print("Mean: ");
  Serial.println(mean, 2);

  Serial.println();
  Serial.println("First 20 samples:");

  for (int i = 0; i < 20; i++) {
    Serial.print(audioBuffer[i]);

    if (i < 19)
      Serial.print(", ");
  }

  Serial.println();

  Serial.println();
  Serial.println("Test complete.");
  Serial.println("============================");

  delay(2000);
}