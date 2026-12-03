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
  if (movement == 'F') {
    return {speed, speed};
  } else if (movement == 'L') {
    return {-speed, speed};
  } else if (movement == 'R') {
    return {speed, -speed};
  } else if (movement == 'B') {
    return {speed, -speed};
  } else {
    return {0, 0};
  }
}
char studentChoose(bool left, bool straight, bool right) {
  if (left) {
    return 'L' // TODO finish the statement with a semicolon
  } else if (straight) {
    return 'F';
  } else if (right) {
    return 'R';
  } else {
    return 'B';
  }
}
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
  const int backAngle = 180; // BLANK_BACK_ANGLE
  const int fullTurn = 360; // BLANK_FULL_TURN
  const int net = (firstAngle + backAngle + lastAngle) % fullTurn;
  if (net == 0) {
    return 'F'; // BLANK_TURN_0
  } else if (net == 90) {
    return 'R'; // BLANK_TURN_90
  } else if (net == 180) {
    return 'B'; // BLANK_TURN_180
  } else {
    return 'L'; // BLANK_TURN_270
  }
}
