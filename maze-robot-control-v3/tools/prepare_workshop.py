"""Rebuild the blank student sketch from the preserved complete firmware."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
base = (ROOT / 'firmware/maze_hc05/maze_hc05.ino').read_text(encoding='utf-8')
student = '''// Version 3 Day 2 student sketch. Edit ONLY the marked exercise block.
// Positive motor command = wheel forward; negative = reverse; range -100..100.
// Five IR sensors, left to right, connect to MCP3008 channels CH0..CH4.
struct MotorPair { int left; int right; };
MotorPair studentMotors(char movement, int speed);
char studentChoose(bool left, bool straight, bool right);
char studentReduce(char first, char last);

// BEGIN STUDENT EXERCISES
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

// Filled automatically by Export passed Arduino sketch. Motors stay stopped
// on power-up; use the armed dashboard to start a real run.
const char WORKSHOP_REPLAY[] = "";
bool workshopLeft = false, workshopRight = false;
void workshopDrive(char movement, int speed);
'''
# Insert after the includes so Arduino's preprocessing sees the type declaration.
needle = 'Adafruit_MCP3008 adc;'
base = base.replace(needle, student+'\n'+needle)
base = base.replace('State state = IDLE, previous = IDLE;', 'void stop(State s); // Prevent Arduino from generating this prototype before the State enum.\nState state = IDLE, previous = IDLE;')
base = base.replace('void stop(State s) {', '''void workshopDrive(char movement, int speed) {
  MotorPair command = studentMotors(movement, speed);
  Motors(command.left, command.right);
}
void stop(State s) {''')
base = base.replace('Motors(baseSpeed + correction, baseSpeed - correction);', '''MotorPair forward = studentMotors('F', baseSpeed);
  Motors(forward.left + correction, forward.right - correction);''')
base = base.replace('Motors(baseSpeed, baseSpeed);', "workshopDrive('F', baseSpeed);")
base = base.replace("Motors(turn == 'L' ? -baseSpeed : baseSpeed, turn == 'L' ? baseSpeed : -baseSpeed);", 'workshopDrive(turn, baseSpeed);')
base = base.replace('void addDecision(char dir, uint16_t advance) {', '''void addDecision(char dir, uint16_t advance) {
  if (dir != 'L' && dir != 'F' && dir != 'R' && dir != 'B') {
    stop(ERROR);
    event(F("STUDENT_LSRB_INCOMPLETE"));
    return;
  }''')
first = base.index('  if (phase == 1) {', base.index('void robotTick()'))
last = base.index('  if (phase == 2) {', first)
base = base[:first]+'''  if (phase == 1) {
    workshopDrive('F', baseSpeed);
    if (now - phaseStart < advanceMs) return;
    // A broad finish marker is supplied on the printable physical field.
    if (b(1) && b(2) && b(5) && b(6)) {
      if (state == SCAN) finish();
      else { stop(PATH_READY); event(F("FINISH")); }
      return;
    }
    addDecision(studentChoose(workshopLeft, b(2) || b(3) || b(4) || b(5), workshopRight), 0);
    return;
  }
'''+base[last:]
first = base.index('    if (b(0) && b(1) && b(2) && w(5)')
last = base.index('  } else if (w(2)', first)
base = base[:first]+'''    workshopLeft = b(0) && b(1);
    workshopRight = b(6) && b(7);
    phase = 1;
    phaseStart = now;
    advanceMs = 30;
    workshopDrive('F', baseSpeed);
    return;
'''+base[last:]
base = base.replace("    addDecision('B', 100);", "    addDecision(state == RUN_PATH ? 'B' : studentChoose(false, false, false), 100);")
base = base.replace('  Motors(0, 0);\n  Serial.println', '''  Motors(0, 0);
  if (sizeof(WORKSHOP_REPLAY) > 1 && sizeof(WORKSHOP_REPLAY) <= MAX_PATH + 1) {
    strcpy(shortPath, WORKSHOP_REPLAY);
    shortLength = sizeof(WORKSHOP_REPLAY) - 1;
    state = PATH_READY;
  }
  Serial.println''')
base = base.replace('HELLO,MAZE_V3,1', 'HELLO,MAZE_WORKSHOP_V3,1')
# Adapt the preserved eight-channel reference to this five-sensor edition.
base = re.sub(r'const uint8_t PWM1 = 5,.*?BUTTON = 8;', '''const uint8_t PWM1 = LEFT_PWM, INA1 = LEFT_IN_A, INB1 = LEFT_IN_B,
  PWM2 = RIGHT_PWM, INA2 = RIGHT_IN_A, INB2 = RIGHT_IN_B, BUTTON = 8;
const int SENSOR_CHANNELS[5] = {IR_LEFT, IR_CENTER_LEFT, IR_CENTER, IR_CENTER_RIGHT, IR_RIGHT};''', base, flags=re.S)
base = re.sub(r'uint16_t low\[8\] = .*?uint16_t raw\[8\], norm\[8\];',
              'uint16_t low[5] = {100,100,100,100,100}, high[5] = {800,800,800,800,800};\nuint16_t raw[5], norm[5];', base, flags=re.S)
base = base.replace('i < 8', 'i < 5').replace('i < 16', 'i < 10').replace('high[i - 8]', 'high[i - 5]')
base = base.replace('index > 7', 'index > 4').replace('adc.readADC(i)', 'adc.readADC(SENSOR_CHANNELS[i])')
base = base.replace('  optimize();\n  stop(PATH_READY);', '  optimize();\n  if (state == ERROR) return;\n  stop(PATH_READY);')
base = base.replace('3500', '2000').replace('7000', '4000')
base = base.replace('(b(0) && b(1)) || (b(6) && b(7))', 'b(0) || b(4)')
base = base.replace('b(0) && b(1)', 'b(0)').replace('b(6) && b(7)', 'b(4)')
base = base.replace('b(1) && b(2) && b(5) && b(6)', 'b(0) && b(1) && b(2) && b(3) && b(4)')
base = base.replace('b(2) || b(3) || b(4) || b(5)', 'b(1) || b(2) || b(3)')
base = base.replace('w(2) && w(3) && w(4) && w(5)', 'w(1) && w(2) && w(3)')
base = base.replace("turn == 'L' ? 0 : 7", "turn == 'L' ? 0 : 4")
# Keep both operands before shortening the stack (including cascaded reductions).
base = re.sub(r'      int a = .*?\n      shortLength -= 3;\n      shortPath\[shortLength\+\+\] = .*?;',
              '''      char reduced = studentReduce(shortPath[shortLength - 3], shortPath[shortLength - 1]);
      if (reduced != 'L' && reduced != 'F' && reduced != 'R' && reduced != 'B') {
        stop(ERROR); event(F("STUDENT_REDUCTION_INCOMPLETE")); return;
      }
      shortLength -= 3;
      shortPath[shortLength++] = reduced;''', base, flags=re.S)
# Unfinished/incorrect wiring must never configure reserved pins or drive motors.
base = base.replace('void setup() {\n  Serial.begin(115200);', '''void setup() {
  Serial.begin(115200);
  if (IR_LEFT != 0 || IR_CENTER_LEFT != 1 || IR_CENTER != 2 || IR_CENTER_RIGHT != 3 || IR_RIGHT != 4 ||
      LEFT_PWM != 5 || LEFT_IN_A != 2 || LEFT_IN_B != 3 ||
      RIGHT_PWM != 6 || RIGHT_IN_A != 4 || RIGHT_IN_B != 7) {
    Serial.println(F("ERR,0,STUDENT_WIRING_INCOMPLETE"));
    while (true) { delay(1000); }
  }''')
folder = ROOT / 'firmware/workshop_robot'
folder.mkdir(exist_ok=True)
(folder / 'workshop_robot.ino').write_text(base, encoding='utf-8')
first = base.index('// BEGIN STUDENT EXERCISES') + len('// BEGIN STUDENT EXERCISES')
last = base.index('// END STUDENT EXERCISES')
scaffold = base[:first] + '\n' + base[last:]
(ROOT / 'workshop/scaffold.sha256').write_text(hashlib.sha256(scaffold.encode()).hexdigest()+'\n')
nodes=[{'id':i,'x':x,'y':y} for i,x,y in [('S',80,280),('A',230,280),('D',230,120),('B',400,280),('E',400,430),('F',620,280)]]
points = {n['id']: {'x':n['x'],'y':n['y']} for n in nodes}
pairs=[('S','A'),('A','D'),('A','B'),('B','E'),('B','F')]
maze={'id':'day2-field-v3','name':'Day 2 competition field','width':700,'height':520,'lineWidth':14,'scale':1,'heading':0,
      'start':'S','finish':'F','graph':{'nodes':nodes,'edges':[{'id':str(i),'a':a,'b':b,'points':[points[a],points[b]]} for i,(a,b) in enumerate(pairs)]},
      'sourceType':'example','verified':True,'warnings':[]}
(ROOT / 'workshop/field.json').write_text(json.dumps(maze,indent=2)+'\n')
print('Created the blank student sketch, scaffold manifest and shared field.')
