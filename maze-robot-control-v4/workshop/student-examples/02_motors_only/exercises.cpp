// Example: Motor values complete, LSRB unfinished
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
