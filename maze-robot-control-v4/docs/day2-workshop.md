# Day 2 workshop

Start the Version 4 app with `docker compose up --build -d` and open [the workshop](http://localhost:3004). Each group needs an Arduino Uno robot with five IR sensors, an MCP3008, a motor driver, a charged battery and a data-capable USB cable. Install Adafruit MCP3008 and Adafruit BusIO. Use one instructor-controlled results recorder for finish order.

| Time | Activity |
| --- | --- |
| 00–15 | Review wheel direction, sensor positions and PD line following. |
| 15–40 | Wire D8 to GND through a momentary button. Review battery power, local calibration and start/stop. |
| 40–60 | Practice LSRB priority and dead-end reduction by hand. |
| 60–105 | Complete the wiring, motor, junction and reduction exercises. Compile, simulate and debug. |
| 105–120 | Confirm the field, pass the learning and replay simulations, export the sketch and flash the Uno. |
| 120–170 | Check wheel direction, calibrate the five IR sensors and run the exported path on battery power. |
| 170–180 | Record the first verified finish and compare the physical run with the simulation. |

## Prepare the field

Use the large course on the left of the reference image. The robot starts near the lower-right corner facing up along the vertical line. The finish is the tall bar at the upper left, reached from its right side. The isolated straight strip in the source image is a separate practice track.

The coordinates and start and finish bars are in `workshop/field.json`. The default 1050 × 1433.6 mm print uses 14 mm nominal line width at 0.7 mm per source pixel. Confirm the actual dimensions, line width, orientation and marker placement before certifying the field. The default finish bar is 28 mm deep in the direction of travel.

Check the firmware with the instructor solution on the actual robot before class. At speed 30, the sketch treats a continuous 175 ms of black under all five sensors as a finish. Verify that the robot clears ordinary intersections before that threshold and detects the finish bar reliably. Timing depends on speed, sensor response and traction. The software simulator uses the finish position and does not validate this physical threshold.

## Verify the exercises and run in order

The completed sample should learn `LLRRLLBLFLLBRFBLLLRRLLBLLBRFRLLFLFBLLFL` and replay `LLRRLFRRLRLFL`. The course contains a loop. Left-first LSRB reaches the finish from the supplied start. Changing the start or priority can produce a different route. The shortest graph route and the student's reduced path serve different exercises.

## Run on battery power

- Flash the exported sketch over USB in Arduino IDE. Unplug USB and power the Uno and motor driver from the robot's battery supply. The motors start stopped.
- To calibrate, hold D8 while powering on. Keep all five sensors over white when you release D8. Sweep every sensor across black tape while the LED blinks slowly, then press D8 to save. Calibration detects sensor polarity and survives power cycles. A fast blink indicates insufficient contrast on at least one sensor. Power cycle with D8 held to retry.
- Verify motor direction and the D8 stop action with the wheels lifted. Place the robot at START, facing up the first corridor. Hold D8 for one second and release. The LED blinks during the 1.5-second countdown. Press D8 during the countdown or run to stop.
- A solid LED indicates a successful finish. A fast blink also indicates a run fault, such as a missing branch or a timeout. After a fault, reset the Uno and place the robot back at START. Return to START before repeating a stopped or completed run.

Record a group's finish only after the instructor sees the robot complete the course without assistance. A simulation certificate unlocks sketch export and lets the instructor record a finish after observing it.
