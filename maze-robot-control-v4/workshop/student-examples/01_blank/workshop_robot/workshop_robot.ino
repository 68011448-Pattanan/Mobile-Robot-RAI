#include <Adafruit_MCP3008.h>
#include <EEPROM.h>

// Version 4 Day 2 student sketch. Edit only the marked exercise block.
// Motor commands range from -100 (reverse) to 100 (forward).
struct MotorPair { int left; int right; };
MotorPair studentMotors(char movement, int speed);
char studentChoose(bool left, bool straight, bool right);
char studentReduce(char first, char last);

// BEGIN STUDENT EXERCISES
// Example: All four trials unfinished
// Wiring quest: replace -1 using the wiring reference in the app.
// IR values are MCP3008 channel numbers; motor values are Uno digital pins.
const int IR_LEFT = -1;
const int IR_CENTER_LEFT = -1;
const int IR_CENTER = -1;
const int IR_CENTER_RIGHT = -1;
const int IR_RIGHT = -1;
const int LEFT_PWM = -1;
const int LEFT_IN_A = -1;
const int LEFT_IN_B = -1;
const int RIGHT_PWM = -1;
const int RIGHT_IN_A = -1;
const int RIGHT_IN_B = -1;

// Exercise 1: replace the two motor values for each movement.
// F: forward; L: left pivot; R: right pivot; B: clockwise U-turn.
// Use speed and -speed. The return value is {left wheel, right wheel}.
MotorPair studentMotors(char movement, int speed) {
  if (movement == 'F') {
    return {0, 0}; // TODO motor values
  } else if (movement == 'L') {
    return {0, 0}; // TODO motor values
  } else if (movement == 'R') {
    return {0, 0}; // TODO motor values
  } else if (movement == 'B') {
    return {0, 0}; // TODO motor values
  } else {
    return {0, 0};
  }
}

// Exercise 2: implement Left -> Straight (F) -> Right -> Back priority.
// Return one of 'L', 'F', 'R', 'B'. '?' means the exercise is unfinished.
char studentChoose(bool left, bool straight, bool right) {
  // TODO LSRB: inspect available branches in the correct order.
  return '?';
}

// Exercise 3: fill the blanks for first -> B -> last.
// Turn angles: L=270, F=0, R=90; B=180. Wrap the sum modulo 360.
char studentReduce(char first, char last) {
  int firstAngle;
  if (first == 'L') {
    firstAngle = 270;
  } else if (first == 'R') {
    firstAngle = 90;
  } else {
    firstAngle = 0;
  }
  int lastAngle;
  if (last == 'L') {
    lastAngle = 270;
  } else if (last == 'R') {
    lastAngle = 90;
  } else {
    lastAngle = 0;
  }
  const int backAngle = 0; // BLANK_BACK_ANGLE
  const int fullTurn = 1; // BLANK_FULL_TURN
  const int net = (firstAngle + backAngle + lastAngle) % fullTurn;
  if (net == 0) {
    return '?'; // BLANK_TURN_0
  } else if (net == 90) {
    return '?'; // BLANK_TURN_90
  } else if (net == 180) {
    return '?'; // BLANK_TURN_180
  } else {
    return '?'; // BLANK_TURN_270
  }
}
// END STUDENT EXERCISES

// The workshop export embeds the path. The D8 button controls the run.
const char WORKSHOP_REPLAY[] = "";
constexpr size_t REPLAY_LENGTH = sizeof(WORKSHOP_REPLAY) - 1;
constexpr uint8_t BUTTON = 8;
constexpr uint8_t SENSOR_COUNT = 5;
const int SENSOR_CHANNELS[SENSOR_COUNT] = {IR_LEFT, IR_CENTER_LEFT, IR_CENTER, IR_CENTER_RIGHT, IR_RIGHT};
const int MOTOR_A[] = {LEFT_IN_A, RIGHT_IN_A};
const int MOTOR_B[] = {LEFT_IN_B, RIGHT_IN_B};
const int MOTOR_PWM[] = {LEFT_PWM, RIGHT_PWM};

enum State { IDLE, WAIT_CALIBRATION, CALIBRATING, COUNTDOWN, RUNNING, STOPPED, FINISHED, ERROR };
enum Phase { FOLLOW, PROBE, ADVANCE, TURN, RELEASE };
void stop(State next); // Give the Arduino sketch preprocessor the enum declaration first.

struct Calibration {
  uint16_t white[SENSOR_COUNT];
  uint16_t black[SENSOR_COUNT];
};
bool validCalibration(const Calibration &values);

Adafruit_MCP3008 adc;
Calibration calibration = {{100, 100, 100, 100, 100}, {800, 800, 800, 800, 800}};
Calibration sweep;
constexpr int CAL_ADDRESS = 104;
constexpr uint32_t CAL_MAGIC = 0x344C4143;
constexpr int MIN_SENSOR_SPAN = 80;
uint16_t norm[SENSOR_COUNT];
int lastPosition = 2000, error = 0, lastError = 0;
const int baseSpeed = 30;
constexpr float KP = .01f, KD = .08f;
constexpr unsigned long CONTROL_MS = 10;
constexpr unsigned long START_HOLD_MS = 1000, COUNTDOWN_MS = 1500;
constexpr unsigned long TURN_TIMEOUT_MS = 2500, RUN_TIMEOUT_MS = 180000;
constexpr unsigned long FINISH_DARK_MS = 175;
State state = IDLE;
Phase phase = FOLLOW;
size_t pathIndex = 0;
unsigned long runStart = 0, countdownStart = 0, lastControl = 0, phaseStart = 0;
unsigned long darkBandStart = 0;
bool onDarkBand = false;
bool workshopLeft = false, workshopRight = false;
char turn = 'F';
uint16_t advanceMs = 0;
bool rawPressed = false, pressed = false, canStartOnRelease = false;
unsigned long buttonChangedAt = 0, pressedAt = 0;

bool validCalibration(const Calibration &values) {
  for (uint8_t i = 0; i < SENSOR_COUNT; ++i) {
    if (values.white[i] > 1023 || values.black[i] > 1023 ||
        abs(int(values.black[i]) - int(values.white[i])) < MIN_SENSOR_SPAN) return false;
  }
  return true;
}

void loadCalibration() {
  uint32_t magic;
  EEPROM.get(CAL_ADDRESS, magic);
  if (magic != CAL_MAGIC) return;
  Calibration saved;
  EEPROM.get(CAL_ADDRESS + sizeof(magic), saved);
  if (validCalibration(saved)) calibration = saved;
}

void startCalibration() {
  for (uint8_t i = 0; i < SENSOR_COUNT; ++i) {
    sweep.white[i] = adc.readADC(SENSOR_CHANNELS[i]);
    sweep.black[i] = sweep.white[i];
  }
  state = CALIBRATING;
}

void sampleCalibration() {
  for (uint8_t i = 0; i < SENSOR_COUNT; ++i) {
    int sample = adc.readADC(SENSOR_CHANNELS[i]);
    int white = sweep.white[i];
    if (abs(sample - white) > abs(int(sweep.black[i]) - white)) sweep.black[i] = sample;
  }
}

void Motors(int left, int right) {
  int values[] = {constrain(left, -100, 100), constrain(right, -100, 100)};
  for (uint8_t i = 0; i < 2; ++i) {
    digitalWrite(MOTOR_A[i], values[i] < 0 ? HIGH : LOW);
    digitalWrite(MOTOR_B[i], values[i] > 0 ? HIGH : LOW);
    analogWrite(MOTOR_PWM[i], abs(values[i]) * 255 / 100);
  }
}

void drive(char movement) {
  MotorPair command = studentMotors(movement, baseSpeed);
  Motors(command.left, command.right);
}

void stop(State next) {
  Motors(0, 0);
  state = next;
  phase = FOLLOW;
}

void saveCalibration() {
  if (!validCalibration(sweep)) {
    stop(ERROR);
    return;
  }
  EEPROM.put(CAL_ADDRESS, uint32_t(0));
  EEPROM.put(CAL_ADDRESS + sizeof(CAL_MAGIC), sweep);
  EEPROM.put(CAL_ADDRESS, CAL_MAGIC);
  calibration = sweep;
  state = IDLE;
}

bool hasReplay() {
  return REPLAY_LENGTH > 0 && REPLAY_LENGTH <= 100;
}

void updateButton(unsigned long now) {
  bool reading = digitalRead(BUTTON) == LOW;
  if (reading != rawPressed) {
    rawPressed = reading;
    buttonChangedAt = now;
  }
  if (pressed == rawPressed || now - buttonChangedAt < 25) return;
  pressed = rawPressed;
  if (pressed) {
    pressedAt = now;
    canStartOnRelease = state == IDLE || state == STOPPED || state == FINISHED;
    if (state == RUNNING || state == COUNTDOWN) stop(STOPPED);
    else if (state == CALIBRATING) saveCalibration();
    return;
  }
  if (state == WAIT_CALIBRATION) {
    startCalibration();
  } else if (canStartOnRelease && hasReplay() && now - pressedAt >= START_HOLD_MS) {
    state = COUNTDOWN;
    countdownStart = now;
  }
  canStartOnRelease = false;
}

void Read() {
  unsigned long weighted = 0;
  unsigned int sum = 0;
  bool onLine = false;
  for (uint8_t i = 0; i < SENSOR_COUNT; ++i) {
    long white = calibration.white[i];
    long span = calibration.black[i] - white;
    long intensity = (adc.readADC(SENSOR_CHANNELS[i]) - white) * 1000L / span;
    norm[i] = constrain(intensity, 0L, 1000L);
    onLine |= norm[i] > 200;
    if (norm[i] > 50) {
      weighted += (unsigned long)norm[i] * i * 1000;
      sum += norm[i];
    }
  }
  if (onLine) lastPosition = weighted / sum;
  int position = onLine ? lastPosition : (lastPosition < 2000 ? 0 : 4000);
  error = position - 2000;
}

bool black(uint8_t sensor) {
  return norm[sensor] > 500;
}

bool centerOnLine() {
  return black(1) || black(2) || black(3);
}

bool allBlack() {
  return black(0) && black(1) && black(2) && black(3) && black(4);
}

void Pid() {
  float correction = KP * error + KD * (error - lastError);
  lastError = error;
  MotorPair forward = studentMotors('F', baseSpeed);
  Motors(forward.left + correction, forward.right - correction);
}

void beginTurn(char direction, unsigned long now, uint16_t advance) {
  turn = direction;
  advanceMs = advance;
  phase = ADVANCE;
  phaseStart = now;
  drive('F');
}

void robotTick(unsigned long now) {
  if (now - runStart >= RUN_TIMEOUT_MS) {
    stop(ERROR);
    return;
  }
  switch (phase) {
    case PROBE: {
      drive('F');
      workshopLeft |= black(0);
      workshopRight |= black(4);
      // The finish bar is twice the nominal line width along the approach.
      if (allBlack()) {
        if (!onDarkBand) darkBandStart = now;
        onDarkBand = true;
        if (now - darkBandStart >= FINISH_DARK_MS) {
          stop(pathIndex == REPLAY_LENGTH ? FINISHED : ERROR);
        }
        return;
      }
      onDarkBand = false;
      if (now - phaseStart < 30) return;
      if (pathIndex >= REPLAY_LENGTH) {
        stop(ERROR);
        return;
      }
      char direction = WORKSHOP_REPLAY[pathIndex];
      bool available = direction == 'B' ||
                       (direction == 'L' && workshopLeft) ||
                       (direction == 'F' && centerOnLine()) ||
                       (direction == 'R' && workshopRight);
      if (!available) {
        stop(ERROR);
        return;
      }
      ++pathIndex;
      beginTurn(direction, now, 0);
      return;
    }
    case ADVANCE:
      drive('F');
      if (now - phaseStart < advanceMs) return;
      phase = turn == 'F' ? RELEASE : TURN;
      phaseStart = now;
      if (phase == RELEASE) Pid();
      else drive(turn);
      return;
    case TURN:
      drive(turn);
      if (now - phaseStart > TURN_TIMEOUT_MS) {
        stop(ERROR);
      } else if (now - phaseStart >= 50 && norm[turn == 'L' ? 0 : 4] >= 100) {
        phase = RELEASE;
        phaseStart = now;
        lastError = error;
      }
      return;
    case RELEASE:
      Pid();
      if (now - phaseStart > 170 && !black(0) && !black(4)) phase = FOLLOW;
      return;
    case FOLLOW:
      if (black(0) || black(4)) {
        workshopLeft = black(0);
        workshopRight = black(4);
        onDarkBand = allBlack();
        darkBandStart = now;
        phase = PROBE;
        phaseStart = now;
        drive('F');
      } else if (!centerOnLine()) {
        if (pathIndex >= REPLAY_LENGTH || WORKSHOP_REPLAY[pathIndex] != 'B') {
          stop(ERROR);
          return;
        }
        ++pathIndex;
        beginTurn('B', now, 100);
      } else {
        Pid();
      }
      return;
  }
}

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  pinMode(LED_BUILTIN, OUTPUT);
  if (IR_LEFT != 0 || IR_CENTER_LEFT != 1 || IR_CENTER != 2 || IR_CENTER_RIGHT != 3 || IR_RIGHT != 4 ||
      LEFT_PWM != 5 || LEFT_IN_A != 2 || LEFT_IN_B != 3 ||
      RIGHT_PWM != 6 || RIGHT_IN_A != 4 || RIGHT_IN_B != 7) {
    state = ERROR;
    return;
  }
  for (uint8_t i = 0; i < 2; ++i) {
    pinMode(MOTOR_A[i], OUTPUT);
    pinMode(MOTOR_B[i], OUTPUT);
    pinMode(MOTOR_PWM[i], OUTPUT);
  }
  Motors(0, 0);
  adc.begin(A0, A1, A2, A3);
  loadCalibration();
  rawPressed = pressed = digitalRead(BUTTON) == LOW;
  if (pressed) state = WAIT_CALIBRATION;
}

void loop() {
  unsigned long now = millis();
  updateButton(now);
  if (state == COUNTDOWN && now - countdownStart >= COUNTDOWN_MS && !rawPressed) {
    state = RUNNING;
    runStart = now;
    pathIndex = 0;
    phase = FOLLOW;
    lastPosition = 2000;
    Read();
    lastError = error;
  }
  if (now - lastControl >= CONTROL_MS) {
    lastControl = now;
    if (state == CALIBRATING) {
      sampleCalibration();
    } else if (state == RUNNING) {
      Read();
      robotTick(now);
    }
  }
  bool led = state == FINISHED || state == WAIT_CALIBRATION ||
             (state == COUNTDOWN && (now / 125) % 2) ||
             (state == CALIBRATING && (now / 250) % 2) ||
             (state == ERROR && (now / 100) % 2);
  digitalWrite(LED_BUILTIN, led ? HIGH : LOW);
}
