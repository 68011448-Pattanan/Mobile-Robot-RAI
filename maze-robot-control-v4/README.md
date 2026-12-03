# Maze Robot Control — Version 4

Version 4 uses the traced RAI competition maze for the five-sensor Day 2 workshop and dashboard simulation. Complete the Arduino wiring, motor, LSRB and path-reduction exercises, then export a passed sketch for the Uno. The exported sketch replays the route on a battery-powered Uno using the D8 button.

## Start on Windows

From the Version 4 directory, with Docker Desktop running:

```powershell
docker compose up --build -d
```

Open [the workshop](http://localhost:3004). The backend runs at [port 8004](http://127.0.0.1:8004/health). To stop this edition, run `docker compose down`.

## Workshop workflow

1. Open `firmware/workshop_robot/workshop_robot.ino` in Arduino IDE and complete the marked exercise block, or edit it in the web app. Save the file and use **Reload saved .ino** if working in Arduino IDE. With the web editor, **Download current sketch** saves a local copy.
2. Compile the exercises and run the simulation. A pass requires the eleven pin checks, four motor checks, all LSRB combinations, all reduction rules, successful learning and replay, and instructor confirmation that the physical field matches.
3. Export the passed Arduino sketch and place it in a `workshop_robot` folder. Install **Adafruit MCP3008** and **Adafruit BusIO**, select Arduino Uno, then compile and upload over USB. The export embeds the reduced path. Motors start stopped.
4. Unplug USB and switch to battery power. Hold the D8 button while powering on to calibrate. Set all five sensors over white and release the button. Sweep all five across the black line, then press D8 to save calibration. The Uno stores it in EEPROM.
5. Place the robot at the lower-right START facing up the first corridor. Hold D8 for one second, then release it. The robot starts after a 1.5-second countdown. Press D8 during the countdown or run to stop. A steady LED marks a successful finish. The instructor records the observed finish in the workshop app.

## Shared field and wiring

The course in `workshop/field.json` traces the large maze on the left of the reference image, including its loop, crossings and dead ends. The isolated straight practice strip is outside the competition course. The source image gives no physical dimensions, so the field SVG uses **0.7 mm per source pixel**, giving **1050 × 1433.6 mm** with **14 mm nominal lines**. Measure the actual field before instructor confirmation. Use **Download physical field SVG** and print at 100% scale. If the field must be rescaled, update `scale` in the JSON and rebuild both services.

Connect S0–S4 left to right to MCP3008 CH0–CH4. Connect the MCP3008 CLK, DOUT, DIN and CS to Uno A0, A1, A2 and A3. Left motor PWM, IN A and IN B go to D5, D2 and D3. Right motor PWM, IN A and IN B go to D6, D4 and D7. Wire the start/stop and calibration button from D8 to GND.

- [Instructor lesson plan and field checks](docs/day2-workshop.md)
- [Student example sketches](workshop/student-examples/README.md)
- [Maze model format](docs/maze-format.md)

## Development

After simulator changes, regenerate the shared Node.js runtime:

```powershell
cd frontend
npm ci
npm run build:workshop
npm run typecheck
```

From the Version 4 directory, run the backend tests after the Docker image builds:

```powershell
docker run --rm -v "${PWD}:/workspace" -w /workspace -e WORKSHOP_FIRMWARE=/workspace/firmware/workshop_robot/workshop_robot.ino -e WORKSHOP_ASSETS=/workspace/workshop -e FIRMWARE_DIR=/workspace/firmware -e DATA_DIR=/tmp/maze-v4-test maze-robot-v4-backend python -m pytest tests -q -p no:cacheprovider
```

After an instructor changes the firmware scaffold, refresh its checksum with `python tools/prepare_workshop.py`, then regenerate the matching example sketches with `python tools/create_student_examples.py`. The field and student exercise block are kept in their own source files.
