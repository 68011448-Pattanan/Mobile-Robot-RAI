"""Exercise the Arduino sketch's standalone controls using simulated pins and sensor inputs."""
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app import workshop as w


ARDUINO = r"""
#pragma once
#include <cstddef>
#include <cstdint>
#include <cstdlib>

constexpr int LOW = 0, HIGH = 1, INPUT_PULLUP = 2, OUTPUT = 3;
constexpr int A0 = 14, A1 = 15, A2 = 16, A3 = 17, LED_BUILTIN = 13;
inline unsigned long fakeTime = 0;
inline bool fakeButton = false;
inline int fakePWM[20]{};
inline int fakeADC[5] = {100, 100, 800, 100, 100};

inline unsigned long millis() { return fakeTime; }
inline void pinMode(int, int) {}
inline int digitalRead(int) { return fakeButton ? LOW : HIGH; }
inline void digitalWrite(int, int) {}
inline void analogWrite(int pin, int value) { fakePWM[pin] = value; }

template<class T>
T constrain(T value, T low, T high) {
  return value < low ? low : value > high ? high : value;
}

struct Adafruit_MCP3008 {
  void begin(int, int, int, int) {}
  int readADC(int channel) { return fakeADC[channel]; }
};
"""

EEPROM = r"""
#pragma once
#include <cstring>

struct TestEEPROM {
  unsigned char memory[1024]{};
  template<class T>
  void get(int address, T &value) { std::memcpy(&value, memory + address, sizeof(T)); }
  template<class T>
  void put(int address, const T &value) { std::memcpy(memory + address, &value, sizeof(T)); }
};
inline TestEEPROM EEPROM;
"""

CHECKS = r"""
#include <cassert>

void advance(unsigned long duration, bool button = false) {
  fakeButton = button;
  for (unsigned long tick = 0; tick < duration; ++tick) {
    ++fakeTime;
    loop();
  }
}

bool motorsOn() {
  return fakePWM[LEFT_PWM] || fakePWM[RIGHT_PWM];
}

void holdAndRelease() {
  advance(1100, true);
  advance(35, false);
}

void checkButton() {
  setup();
  advance(1200);
  assert(state == IDLE && !motorsOn());
  advance(100, true);
  advance(1600);
  assert(state == IDLE && !motorsOn());

  holdAndRelease();
  advance(1200);
  assert(state == COUNTDOWN && !motorsOn());
  advance(1600, true);
  advance(1700);
  assert(state == STOPPED && !motorsOn());

  holdAndRelease();
  advance(1500);
  assert(state == RUNNING && motorsOn());
  advance(1600, true);
  advance(1700);
  assert(state == STOPPED && !motorsOn());
}

void checkFinish() {
  holdAndRelease();
  advance(1500);
  assert(state == RUNNING);
  for (int i = 0; i < 5; ++i) fakeADC[i] = 800;
  advance(140);
  fakeADC[0] = fakeADC[1] = fakeADC[3] = fakeADC[4] = 100;
  advance(20);
  assert(state == RUNNING && pathIndex == 1 && turn == 'L');

  for (int i = 0; i < 5; ++i) fakeADC[i] = 800;
  phase = FOLLOW;
  advance(220);
  assert(state == ERROR && !motorsOn());

  state = STOPPED;
  holdAndRelease();
  advance(1500);
  assert(state == RUNNING);
  pathIndex = REPLAY_LENGTH;
  advance(220);
  assert(state == FINISHED && !motorsOn());
}

void checkCalibration() {
  fakeButton = true;
  setup();
  advance(1100, true);
  assert(state == WAIT_CALIBRATION && !motorsOn());
  for (int i = 0; i < 5; ++i) fakeADC[i] = i % 2 ? 850 : 150;
  advance(35);
  assert(state == CALIBRATING && !motorsOn());
  for (int i = 0; i < 5; ++i) fakeADC[i] = i % 2 ? 150 : 850;
  advance(100);
  advance(1100, true);
  advance(35);
  assert(state == IDLE && !motorsOn());
  calibration.white[0] = 100;
  setup();
  assert(calibration.white[0] == 150 && calibration.black[0] == 850);
  assert(calibration.white[1] == 850 && calibration.black[1] == 150);
  Read();
  assert(allBlack());
}

int main() {
  checkButton();
  checkFinish();
  checkCalibration();
}
"""


def test_export_operates_without_a_host(tmp_path):
    source = w.FIRMWARE.read_text(encoding='utf-8')
    first = source.index(w.BEGIN) + len(w.BEGIN)
    last = source.index(w.END)
    answer = (w.ASSETS / 'instructor/solution.cpp').read_text(encoding='utf-8')
    sketch = source[:first] + '\n' + answer + source[last:]
    sketch = w.REPLAY.sub('const char WORKSHOP_REPLAY[] = "LLRRLFRRLRLFL";', sketch)
    (tmp_path / 'Adafruit_MCP3008.h').write_text(ARDUINO, encoding='utf-8')
    (tmp_path / 'EEPROM.h').write_text(EEPROM, encoding='utf-8')
    harness = tmp_path / 'standalone.cpp'
    harness.write_text(sketch + CHECKS, encoding='utf-8')
    executable = tmp_path / 'standalone.exe'
    subprocess.run([os.getenv('CXX', 'g++'), '-std=c++17', '-I', str(tmp_path),
                    str(harness), '-o', str(executable)], check=True, timeout=15)
    subprocess.run([str(executable)], check=True, timeout=5, cwd=tmp_path)
