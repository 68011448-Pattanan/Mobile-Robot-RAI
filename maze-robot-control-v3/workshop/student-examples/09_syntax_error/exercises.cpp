// Example: Incomplete statement: missing semicolon
const int IR_LEFT = 0;
const int IR_CENTER_LEFT = 1;
const int IR_CENTER = 2;
const int IR_CENTER_RIGHT = 3;
const int IR_RIGHT = 4;
const int LEFT_PWM = 5;
const int LEFT_IN_A = 2;
const int LEFT_IN_B = 3;
const int RIGHT_PWM = 6;
const int RIGHT_IN_A = 4;
const int RIGHT_IN_B = 7;
MotorPair studentMotors(char movement, int speed) {
  if (movement == 'F') return {speed, speed};
  if (movement == 'L') return {-speed, speed};
  if (movement == 'R') return {speed, -speed};
  if (movement == 'B') return {speed, -speed};
  return {0, 0};
}
char studentChoose(bool left, bool straight, bool right) {
  if (left) return 'L' // TODO finish the statement with a semicolon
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
