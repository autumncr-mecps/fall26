
#include <Arduino.h>
#include <Wire.h>
#include <math.h>

// ============================================================
// ECPS 216 - I2C MASTER
//

// MODE 1: Text Message / Echo
// MODE 2: Waveform Streaming
//
// Additional Features:
// - Add/remove noise during streaming
// - Enable/disable second slave during streaming
// - Change second slave waveform
// - Live communication statistics
//
// AR: Don't need to define this in the library because these
// are the hardware I2C pins for our ESP
// Wiring:
// SCL = GPIO22
// SDA = GPIO21
// 
// ============================================================

// AR: I2C address
#define A_ADDR 0x68
#define B_ADDR 0x69

// ============================================================
// COMMUNICATION STATISTICS
// ============================================================

struct Stats {
  uint32_t messages = 0;
  uint64_t bus_micros = 0;
  uint32_t start_millis = 0;
};

void recordFrame(Stats &s, uint32_t startedAt) {
  ++s.messages;
  s.bus_micros += uint32_t(micros() - startedAt);
}

void printStats(const Stats &s) {
  uint32_t elapsed = millis() - s.start_millis;
  uint32_t bytes = s.messages * 32;

  Serial.printf(
    "[Stats] Messages: %lu | Bytes: %lu | "
    "Avg Message: %.2f ms | Elapsed: %.1f s | "
    "Effective: %.0f B/s\n",
    (unsigned long)s.messages,
    (unsigned long)bytes,
    s.messages
      ? (double)s.bus_micros / s.messages / 1000.0
      : 0.0,
    elapsed / 1000.0,
    elapsed
      ? (double)bytes * 1000.0 / elapsed
      : 0.0
  );
}

// ============================================================
// SERIAL INPUT
// ============================================================

size_t readLine(char *buf, size_t cap) {
  size_t n = 0;

  while (true) {
    if (Serial.available()) {
      int c = Serial.read();

      if (c == '\r') continue;
      if (c == '\n') break;

      if (c >= 0 && n + 1 < cap) {
        buf[n++] = char(c);
      }
    }

    delay(1);
  }

  buf[n] = '\0';
  return n;
}

void ask(
  const char *label,
  char *buf,
  size_t capacity
) {
  Serial.print(label);
  readLine(buf, capacity);
  Serial.println(buf);
}

// ============================================================
// SLAVE SELECTION
// ============================================================

int getSlave() {
  char target[8];

  ask(
    "Target slave (A/B): ",
    target,
    sizeof(target)
  );

  if (target[0] == 'A' || target[0] == 'a') {
    return A_ADDR;
  }

  if (target[0] == 'B' || target[0] == 'b') {
    return B_ADDR;
  }

  return -1;
}

// ============================================================
// ORIGINAL TWO-FRAME SPI EXCHANGE
// ============================================================

bool textExchange(
  int addr,
  char *tx,
  size_t txLength,
  char reply[32],
  Stats &stats
) {

  uint32_t started = micros();

  // SEND MESSAGE
  // AR: new transmission
  Wire.beginTransmission(addr);
  size_t count = txLength > 32 ? 32 : txLength;
  // AR: Do this in a for loop to ensure only 32
  for (size_t i = 0; i < count; ++i) {
    Wire.print(tx[i]);
  }
  Serial.println();
  uint8_t error = Wire.endTransmission(true);
  if (error) {
    Serial.printf("Error occurred during transmission: %u\n", error);
  }
  recordFrame(stats, started);
  delay(20);

  // FRAME 2: RECEIVE REPLY
  started = micros();
  // AR: I don't actually know why this is necessary. It appears that
  // the message, as printed by the slave, is correct, but when I don't
  // include this for some reason in prints the previous message. I
  // tried a lot of different ways to fix this and couldn't figure it
  // out so I'm just leaving it here
  Wire.requestFrom(addr, 32);
  uint8_t bytes_received = Wire.requestFrom(addr, 32);
  if (bytes_received > 0 && bytes_received <= 32) {
    Wire.readBytes(reply, bytes_received);
  }
  else {
    Serial.printf("Error: Received %d bytes\n", bytes_received);
  }
  recordFrame(stats, started);
  // Check reply
  for (int i = 0; i < 32; ++i) {
    if (reply[i] >= 32 && reply[i] <= 126) {
      return true;
    }
  }

  return false;
}

// ============================================================
// MODE 1 - TEXT MESSAGE / ECHO
// ============================================================

void runTextMode() {

  Serial.println("\n--- TEXT MODE ---");

  Serial.println(
    "Press Enter at slave prompt to return to menu."
  );

  Stats stats;
  stats.start_millis = millis();

  while (true) {

    char target[8];

    ask(
      "Target slave (A/B): ",
      target,
      sizeof(target)
    );

    if (target[0] == '\0') {
      return;
    }

    int addr =
      (target[0] == 'A' || target[0] == 'a') ? A_ADDR :
      (target[0] == 'B' || target[0] == 'b') ? B_ADDR :
      -1;

    if (addr < 0) {
      Serial.println("Choose A or B.");
      continue;
    }

    char message[64];

    ask(
      "Message (<=32 chars): ",
      message,
      sizeof(message)
    );

    char reply[32] = {};

    bool received = textExchange(
      addr,
      message,
      strlen(message),
      reply,
      stats
    );

    if (!received) {
      Serial.println("No printable reply received.");
      printStats(stats);
      continue;
    }

    Serial.print(
      addr == A_ADDR
        ? "Reply from Slave-A: "
        : "Reply from Slave-B: "
    );

    for (uint8_t c : reply) {
      if (c >= 32 && c <= 126) {
        Serial.write(c);
      }
    }

    Serial.println();

    // Statistics after each exchange
    printStats(stats);
  }
}

// ============================================================
// WAVEFORM GENERATION
// ============================================================

uint8_t sampleFor(
  int shape,
  float phase,
  float amplitude
) {

  float s;

  // Square wave
  if (shape == 2) {
    s = sinf(phase) >= 0 ? 1.0f : -1.0f;
  }

  // Triangle wave
  else if (shape == 3) {
    s = (2.0f / PI) * asinf(sinf(phase));
  }

  // Sine wave
  else {
    s = sinf(phase);
  }

  int value = lroundf(
    100.0f + amplitude * s
  );

  return uint8_t(
    constrain(value, 0, 200)
  );
}

// ============================================================
// YES / NO INPUT
// ============================================================

bool askYesNo(const char *question) {

  char answer[12];

  ask(
    question,
    answer,
    sizeof(answer)
  );

  return (
    answer[0] == 'y' ||
    answer[0] == 'Y'
  );
}

// ============================================================
// SEND ONE WAVEFORM FRAME
// ============================================================

void sendWaveFrame(
  int addr,
  int shape,
  uint8_t sample,
  Stats &stats
) {

  uint8_t packet[32] = {
    'W',
    'V',
    1,
    uint8_t(shape),
    sample
  };

  uint32_t started = micros();
  Wire.beginTransmission(addr);
  Wire.write(packet, 32);
  uint8_t error = Wire.endTransmission(true);
  if (error) {
    Serial.printf("Error occurred during transmission: %u\n", error);
  }

  recordFrame(stats, started);
}

// ============================================================
// LIVE COMMAND PROCESSING
// ============================================================

bool waveCommand(
  char *line,
  bool &addNoise,
  int &noiseLevel,
  bool &dual,
  int &otherShape,
  int firstShape,
  const Stats &stats
) {

  // Ignore leading spaces
  while (*line == ' ') {
    ++line;
  }

  // STOP STREAMING
  if (line[0] == 'q' || line[0] == 'Q') {
    return true;
  }

  // ==========================================================
  // NOISE COMMANDS
  //
  // n       -> Toggle noise ON/OFF
  // n 15    -> Noise intensity +/-15
  // n 0     -> Disable noise
  // ==========================================================

  if (line[0] == 'n' || line[0] == 'N') {

    if (line[1] == '\0') {

      addNoise = !addNoise;

      if (addNoise && noiseLevel == 0) {
        noiseLevel = 15;
      }
    }

    else {

      char *end;

      long level = strtol(
        line + 1,
        &end,
        10
      );

      while (*end == ' ') {
        ++end;
      }

      if (
        end == line + 1 ||
        *end ||
        level < 0 ||
        level > 30
      ) {
        Serial.println(
          "Use n or n 0..30."
        );
        return false;
      }

      noiseLevel = int(level);
      addNoise = noiseLevel > 0;
    }

    Serial.printf(
      "Noise: %s (+/-%d)\n",
      addNoise ? "ON" : "OFF",
      noiseLevel
    );
  }

  // ==========================================================
  // DUAL-SLAVE COMMANDS
  //
  // d       -> Toggle second slave ON/OFF
  // d 1     -> Second slave sine
  // d 2     -> Second slave square
  // d 3     -> Second slave triangle
  // ==========================================================

  else if (line[0] == 'd' || line[0] == 'D') {

    if (line[1] == '\0') {

      dual = !dual;

      // Choose a different default waveform
      if (otherShape == 0) {

        otherShape =
          (firstShape == 1) ? 2 : 1;
      }
    }

    else {

      char *end;

      long shape = strtol(
        line + 1,
        &end,
        10
      );

      while (*end == ' ') {
        ++end;
      }

      if (
        end == line + 1 ||
        *end ||
        shape < 1 ||
        shape > 3 ||
        shape == firstShape
      ) {

        Serial.println(
          "Use d or d 1..3 "
          "(different from first waveform)."
        );

        return false;
      }

      otherShape = int(shape);
      dual = true;
    }

    Serial.printf(
      "Second slave: %s | waveform: %d\n",
      dual ? "ON" : "OFF",
      otherShape
    );
  }

  // ==========================================================
  // SETTINGS / STATISTICS
  // ==========================================================

  else if (line[0] == 's' || line[0] == 'S') {

    Serial.printf(
      "Noise: %s (+/-%d) | "
      "Second slave: %s | waveform: %d\n",

      addNoise ? "ON" : "OFF",
      noiseLevel,

      dual ? "ON" : "OFF",
      otherShape
    );

    printStats(stats);
  }

  else if (line[0] != '\0') {

    Serial.println(
      "Commands: n, n 15, n 0, "
      "d, d 2, s, q"
    );
  }

  return false;
}

// ============================================================
// MODE 2 - WAVEFORM STREAMING
// ============================================================

void runWaveMode() {

  Serial.println("\n--- WAVEFORM MODE ---");

  Serial.println(
    "Open selected slave's Serial Plotter at 115200."
  );

  int addr = getSlave();

  if (addr < 0) {
    Serial.println("Choose A or B.");
    return;
  }

  char input[24];

  // ==========================================================
  // INITIAL WAVEFORM SETTINGS
  // ==========================================================

  ask(
    "Waveform (1=sine, 2=square, 3=triangle): ",
    input,
    sizeof(input)
  );

  int shape = atoi(input);

  if (shape < 1 || shape > 3) {
    Serial.println("Invalid waveform.");
    return;
  }

  ask(
    "Amplitude (0-100, default 80): ",
    input,
    sizeof(input)
  );

  float amplitude =
    input[0] ? atof(input) : 80.0f;

  if (!(amplitude >= 0 && amplitude <= 100)) {
    Serial.println("Invalid amplitude.");
    return;
  }

  ask(
    "Frequency Hz (0.1-5, default 1): ",
    input,
    sizeof(input)
  );

  float frequency =
    input[0] ? atof(input) : 1.0f;

  if (!(frequency >= 0.1f && frequency <= 5)) {
    Serial.println("Invalid frequency.");
    return;
  }

  // ==========================================================
  // INITIAL NOISE SETTINGS
  // ==========================================================

  bool addNoise = askYesNo(
    "Add noise? (y/n): "
  );

  int noiseLevel = 0;

  if (addNoise) {

    ask(
      "Noise range (+/- 0-30, default 15): ",
      input,
      sizeof(input)
    );

    noiseLevel =
      input[0] ? atoi(input) : 15;

    if (
      noiseLevel < 0 ||
      noiseLevel > 30
    ) {

      Serial.println(
        "Invalid noise range."
      );

      return;
    }
  }

  // ==========================================================
  // INITIAL DUAL-SLAVE SETTINGS
  // ==========================================================

  bool dual = askYesNo(
    "Send a different waveform to the "
    "other slave too? (y/n): "
  );

  int otherCs =
    (addr == A_ADDR) ? B_ADDR : A_ADDR;

  int otherShape = 0;

  if (dual) {

    ask(
      "Other slave waveform "
      "(1=sine, 2=square, 3=triangle): ",
      input,
      sizeof(input)
    );

    otherShape = atoi(input);

    if (
      otherShape < 1 ||
      otherShape > 3 ||
      otherShape == shape
    ) {

      Serial.println(
        "Choose a different waveform."
      );

      return;
    }
  }

  // ==========================================================
  // START STREAMING
  // ==========================================================

  while (Serial.available()) {
    Serial.read();
  }

  Serial.println(
    "\nStreaming at 50 samples/second per slave."
  );

  Serial.println("\nLIVE COMMANDS:");

  Serial.println(
    "n    = Toggle noise"
  );

  Serial.println(
    "n 15 = Set noise intensity to +/-15"
  );

  Serial.println(
    "n 0  = Disable noise"
  );

  Serial.println(
    "d    = Toggle second slave"
  );

  Serial.println(
    "d 2  = Enable second slave with square wave"
  );

  Serial.println(
    "s    = Show settings and statistics"
  );

  Serial.println(
    "q    = Stop and return to menu"
  );

  Serial.println(
    "\nType a command and press Enter."
  );

  Serial.println(
    "Statistics update every 5 seconds."
  );

  // Timing variables
  uint32_t nextSample = millis();
  uint32_t lastReport = millis();
  uint32_t index = 0;

  Stats stats;
  stats.start_millis = millis();

  // Serial command buffer
  char command[32] = {};
  size_t commandLength = 0;

  // ==========================================================
  // MAIN STREAMING LOOP
  // ==========================================================

  while (true) {

    // ========================================================
    // PROCESS LIVE SERIAL COMMANDS
    // ========================================================

    while (Serial.available()) {

      int c = Serial.read();

      if (c == '\r') {
        continue;
      }

      // Complete command received
      if (c == '\n') {

        command[commandLength] = '\0';

        bool stop = waveCommand(
          command,
          addNoise,
          noiseLevel,
          dual,
          otherShape,
          shape,
          stats
        );

        commandLength = 0;

        if (stop) {

          Serial.println(
            "Stopped. Final statistics:"
          );

          printStats(stats);

          return;
        }
      }

      // Store incoming characters
      else if (
        commandLength + 1 < sizeof(command)
      ) {

        command[commandLength++] = char(c);
      }
    }

    uint32_t now = millis();

    // ========================================================
    // PERIODIC STATISTICS
    // ========================================================

    if (
      uint32_t(now - lastReport) >= 5000
    ) {

      printStats(stats);
      lastReport = now;
    }

    // ========================================================
    // SAMPLING INTERVAL: 20 ms
    // ========================================================

    if (int32_t(now - nextSample) < 0) {
      delay(1);
      continue;
    }

    nextSample += 20;

    if (int32_t(now - nextSample) > 0) {
      nextSample = now + 20;
    }

    // ========================================================
    // GENERATE WAVEFORM SAMPLE
    // ========================================================

    float phase =
      2.0f * PI * frequency *
      (float(index++) / 50.0f);

    int sample = sampleFor(
      shape,
      phase,
      amplitude
    );

    // Add noise if enabled
    if (addNoise) {

      sample = constrain(
        sample + random(
          -noiseLevel,
          noiseLevel + 1
        ),
        0,
        200
      );
    }

    // ========================================================
    // SEND TO FIRST SLAVE
    // ========================================================

    sendWaveFrame(
      addr,
      shape,
      uint8_t(sample),
      stats
    );

    // ========================================================
    // SEND TO SECOND SLAVE IF ENABLED
    // ========================================================

    if (dual) {

      int otherSample = sampleFor(
        otherShape,
        phase,
        amplitude
      );

      // Add noise to second waveform
      if (addNoise) {

        otherSample = constrain(
          otherSample + random(
            -noiseLevel,
            noiseLevel + 1
          ),
          0,
          200
        );
      }

      sendWaveFrame(
        otherCs,
        otherShape,
        uint8_t(otherSample),
        stats
      );
    }
  }
}

// ============================================================
// SETUP
// ============================================================

void setup() {

  Serial.begin(115200);

  // AR: Wire implementation is pretty simple
  Wire.begin();

  Serial.println(
    "ECPS 216 - I2C Master"
  );
}

// ============================================================
// MAIN MENU
// ============================================================

void loop() {

  char choice[8];

  Serial.println("\n=== MAIN MENU ===");

  Serial.println(
    "1 - Text / Echo"
  );

  Serial.println(
    "2 - Waveform + Live Controls"
  );

  ask(
    "Select mode (1/2): ",
    choice,
    sizeof(choice)
  );

  if (choice[0] == '1') {
    runTextMode();
  }

  else if (choice[0] == '2') {
    runWaveMode();
  }

  else {
    Serial.println("Choose 1 or 2.");
  }
}
