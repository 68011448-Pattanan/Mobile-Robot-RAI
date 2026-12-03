
/*
  TCRT5000 Analog Sensor Robot
  Sensor analog output: A1
  Digital sensor output: Not used

  Motor Driver: L298N

  Behavior:
  1. Move forward
  2. Detect black using analog sensor
  3. Continue moving for 500 ms
  4. Brake for 150 ms
  5. Stop permanently
*/

// ---------- SENSOR ----------
const byte IR_PIN = A1;

// Adjust after sensor calibration
const int BLACK_MIN = 0;
const int BLACK_MAX = 43;

// ---------- MOTOR ----------
const byte enPins[2]  = {5, 6};
const byte in1Pins[2] = {7, 9};
const byte in2Pins[2] = {8, 10};

const int DRIVE_PWM = 110;

// ---------- SERIAL ----------
unsigned long lastPrintTime = 0;

// Read analog sensor
int readIR() {
  return analogRead(IR_PIN);
}

// Move both motors forward
void moveForward(int pwm) {
  for (byte i = 0; i < 2; i++) {
    digitalWrite(in1Pins[i], HIGH);
    digitalWrite(in2Pins[i], LOW);
    analogWrite(enPins[i], pwm);
  }
}

// Brake then disable motors
void stopRobot() {

  // Active braking
  for (byte i = 0; i < 2; i++) {
    digitalWrite(in1Pins[i], HIGH);
    digitalWrite(in2Pins[i], HIGH);
    analogWrite(enPins[i], 255);
  }

  delay(150);

  // Disable motors
  for (byte i = 0; i < 2; i++) {
    analogWrite(enPins[i], 0);
    digitalWrite(in1Pins[i], LOW);
    digitalWrite(in2Pins[i], LOW);
  }
}

void setup() {
  Serial.begin(9600);

  pinMode(IR_PIN, INPUT);

  for (byte i = 0; i < 2; i++) {
    pinMode(enPins[i], OUTPUT);
    pinMode(in1Pins[i], OUTPUT);
    pinMode(in2Pins[i], OUTPUT);

    digitalWrite(enPins[i], LOW);
    digitalWrite(in1Pins[i], LOW);
    digitalWrite(in2Pins[i], LOW);
  }

  Serial.println("=== Robot Started ===");

  delay(1000);
}

void loop() {

  // Read only analog A1
  int irValue = readIR();

  // Display sensor reading every 200 ms
  if (millis() - lastPrintTime >= 200) {
    lastPrintTime = millis();

    Serial.print("A1 Analog = ");
    Serial.print(irValue);
    Serial.println(" | MOVING");
  }

  // Detect black
  bool blackDetected =
    (irValue >= BLACK_MIN &&
     irValue <= BLACK_MAX);

  if (blackDetected) {

    Serial.println("BLACK DETECTED!");

    // Continue forward for 500 ms
    moveForward(DRIVE_PWM);
    delay(500);

    // Brake and stop
    stopRobot();

    Serial.println("ROBOT STOPPED.");

    // Stop permanently until reset
    while (true) {
    }
  }

  // Continue forward if black not detected
  moveForward(DRIVE_PWM);

  delay(20);
}
