# Student examples โ€” five-sensor edition

Each folder contains a complete `workshop_robot/workshop_robot.ino` and its marked exercise block in `exercises.cpp`. Load the `.ino` using **Load edited .ino** in Day 2 workshop, compile, and run the simulation. Open the C++ spellbook to inspect or edit motor values and LSRB. Pin dropdowns and path-reduction blanks stay synchronized with the same source.

The blank starter on disk remains unfinished. Loading an example does not overwrite it; **Reload saved .ino** restores it. For a hardware upload, pass all four trials, confirm the field matches, and export the passed Arduino sketch with its replay path.

| Case | What to observe | Eligible after field confirmation? |
| --- | --- | --- |
| 00_complete | Completes all four trials, learns the competition course, and replays `LLRRLFRRLRLFL`. | Yes |
| 01_blank | All trials unfinished; wiring check prevents simulation motion. | No |
| 02_motors_only | Wiring and motors complete; LSRB and reduction unfinished. | No |
| 03_lsrb_only | LSRB and reduction complete; wiring and motors unfinished. | No |
| 04_missing_left_motor | Chooses L but cannot pivot; turn timeout. | No |
| 05_missing_back_logic | Cannot choose a U-turn at the first dead end. | No |
| 06_missing_right_logic | The right-only branch check fails and learning runs out of path memory. | No |
| 07_wrong_priority | Straight-first priority can loop on this course and exhaust path memory. | No |
| 08_wrong_left_motor | Left pivot signs are reversed; turn timeout. | No |
| 09_syntax_error | Missing semicolon; compile diagnostic points into the .ino. | No |
| 10_wrong_sensor_pin | Right sensor uses CH7 instead of CH4; wiring check prevents motion. | No |
| 11_wrong_reduction | Returns R for a zero-angle triple. The replay attempts a turn with no matching branch. | No |

Certification checks eleven sensor/motor pin assignments, four motor movements at every speed 1โ€“100, all eight LSRB inputs, all nine reduction rules, successful learning and replay, and instructor field confirmation. Reaching this particular field's goal alone is insufficient.

The complete exercise block is [00_complete/exercises.cpp](00_complete/exercises.cpp); the instructor answer is [../instructor/solution.cpp](../instructor/solution.cpp). Copy the entire exercise block, including pin constants and `studentReduce`, when replacing the starter block.

Regenerate examples with `python tools/create_student_examples.py`. Check them against the running backend with `python tools/check_student_examples.py`. `verification.json` records the latest results; these checks do not create physical scoreboard entries.
