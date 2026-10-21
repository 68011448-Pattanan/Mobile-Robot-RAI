// Example: LSRB complete, motor values unfinished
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
  if (movement == 'F') return {0, 0}; // TODO motor values
  if (movement == 'L') return {0, 0}; // TODO motor values
  if (movement == 'R') return {0, 0}; // TODO motor values
  if (movement == 'B') return {0, 0}; // TODO motor values
  return {0, 0};
}

char studentChoose(bool left, bool straight, bool right) {
  if (left) return 'L';
  if (straight) return 'F';
  if (right) return 'R';
  return 'B';
}
char studentReduce(char first, char last) {
  const int firstAngle = first == 'L' ? 270 : first == 'R' ? 90 : 0;
  const int lastAngle = last == 'L' ? 270 : last == 'R' ? 90 : 0;
  const int backAngle = 180; // BLANK_BACK_ANGLE
  const int fullTurn = 360; // BLANK_FULL_TURN
  const int net = (firstAngle + backAngle + lastAngle) % fullTurn;
  if (net == 0) return 'F'; // BLANK_TURN_0
  if (net == 90) return 'R'; // BLANK_TURN_90
  if (net == 180) return 'B'; // BLANK_TURN_180
  return 'L'; // BLANK_TURN_270
}
