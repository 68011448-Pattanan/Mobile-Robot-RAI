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
  if (movement == 'F') return {speed, speed};
  if (movement == 'L') return {-speed, speed};
  if (movement == 'R') return {speed, -speed};
  if (movement == 'B') return {speed, -speed};
  return {0, 0};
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
  const int firstAngle = first == 'L' ? 270 : first == 'R' ? 90 : 0;
  const int lastAngle = last == 'L' ? 270 : last == 'R' ? 90 : 0;
  const int backAngle = 0; // BLANK_BACK_ANGLE
  const int fullTurn = 1; // BLANK_FULL_TURN
  const int net = (firstAngle + backAngle + lastAngle) % fullTurn;
  if (net == 0) return '?'; // BLANK_TURN_0
  if (net == 90) return '?'; // BLANK_TURN_90
  if (net == 180) return '?'; // BLANK_TURN_180
  return '?'; // BLANK_TURN_270
}
