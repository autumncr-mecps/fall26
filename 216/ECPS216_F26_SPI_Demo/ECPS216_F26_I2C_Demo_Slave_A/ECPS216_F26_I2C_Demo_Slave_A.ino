
#include <Arduino.h>
#include <string.h>
#include <Wire.h>
#include "driver/gpio.h"
#include "esp_timer.h"

// ============================================================
// ECPS 216 - I2C SLAVE A
//
// Mode 1: Receive text / send echo
// Mode 2: Receive waveform / Serial Plotter
//
// Wiring:
// SCL = GPIO22
// SDA = GPIO21
//
// Serial: 115200 baud
// ============================================================

#define SLAVE_NAME "A_READY"
#define ADDR 0x68

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

// ============================================================
// BUFFERS
// ============================================================
uint8_t rxbuf[32];
uint8_t txbuf[32];

static uint8_t next_tx[32] = SLAVE_NAME;

uint32_t waveformSamples = 0;

// ============================================================
// LED TIMER
// ============================================================

esp_timer_handle_t ledTimer = nullptr;

// Turn off LED when timer expires
void ledOff(void *) {
  digitalWrite(LED_BUILTIN, LOW);
}

// Start a visible 150 ms LED pulse
void visibleBlink() {
  digitalWrite(LED_BUILTIN, HIGH);
  // Stop any previously running timer
  esp_timer_stop(ledTimer);
  // 150,000 microseconds = 150 ms
  esp_timer_start_once(ledTimer, 150000);
}

// ============================================================
// IDENTIFY WAVEFORM PACKETS
// ============================================================

bool isWavePacket(const uint8_t *b) {
  return (
    b[0] == 'W' &&
    b[1] == 'V' &&
    b[2] == 1 &&
    b[3] >= 1 &&
    b[3] <= 3
  );
}

// ============================================================
// AR: On request, reply with most recent RX
// ============================================================
void onRequest() {
  Serial.print("Sending ");
  Serial.println((char *)next_tx);
  Wire.write(next_tx, 32);
}

// ============================================================
// AR: onReceive has most of the stuff that used to be in loop
// ============================================================
void onReceive(int len) {
  // AR: Read up to 32 bits of the message from the master
  memset(rxbuf, 0, sizeof(rxbuf));
  len = len <= 32 ? len : 32;
  for (int i = 0; i < len; i++) {
    if (Wire.available()) {
      rxbuf[i] = Wire.read();
    }
  }

  // ==========================================================
  // MODE 2 - WAVEFORM RECEPTION
  // ==========================================================
  if (isWavePacket(rxbuf)) {
    // Extract sample
    uint8_t sample = rxbuf[4];
    // Send numerical value to Serial Plotter
    Serial.println(sample);

    waveformSamples++;

    // Blink every 50 samples (~1 second)
    if (waveformSamples % 50 == 0) {
      visibleBlink();
    }

    // No echo required for waveform packets
    memset(next_tx, 0, sizeof(next_tx));

    return;
  }

  // ==========================================================
  // MODE 1 - TEXT RECEPTION
  // ==========================================================
  // Display received message
  Serial.print("RX: ");
  Serial.println((char *)rxbuf);

  // Prepare echo reply
  char reply[64];

  snprintf(
    reply,
    sizeof(reply),
    "Echo: [%s]",
    rxbuf
  );

  memset(next_tx, 0, sizeof(next_tx));

  strncpy(
    (char *)next_tx,
    reply,
    sizeof(next_tx) - 1
  );
}

// ============================================================
// SETUP
// ============================================================

void setup() {
  // LED initialization
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  // Serial initialization
  Serial.begin(115200);
  delay(100);
  Serial.println(SLAVE_NAME);

  // Configure independent LED timer
  esp_timer_create_args_t timerConfig = {};

  timerConfig.callback = &ledOff;
  timerConfig.name = "spi_led";

  if (esp_timer_create(
        &timerConfig,
        &ledTimer
      ) != ESP_OK) {

    while (true) {
      digitalWrite(
        LED_BUILTIN,
        !digitalRead(LED_BUILTIN)
      );
      delay(150);
    }
  }

  // AR: Much simpler setup for Wire
  Wire.onReceive(onReceive);
  Wire.onRequest(onRequest);
  Wire.begin((uint8_t)ADDR);
}

// ============================================================
// AR: Wire doesn't need anything in the main loop, because
// everything is handled by onReceive nad onRequest
// ============================================================

void loop() {
}
