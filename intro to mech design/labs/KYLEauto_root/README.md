# `KYLEauto_root` (`labs/KYLEauto_root`) — Hardware PWM Remapped 4-DOF Autonomous Arm

> **Live Interactive Simulator**: [Open KYLEauto 10-Stage Trajectory Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

![KYLEauto Architecture and Timeline](../../visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png)

---

## 1. System Overview & Variant Comparison (`KYLEauto_root.ino` vs `KYLEauto.ino`)

`KYLEauto_root/KYLEauto.ino` is the hardware-PWM-remapped, state-consistent release of the autonomous **seek-and-retrieve state machine** for the **4-DOF servo robotic arm** (`Waist=D3, Shoulder=D5, Wrist=D6, Claw=D9`, `HC-SR04` on `D10/D11`):
- Fixes the `curWr` initialization bug (`curWr = 30°` matching `setup()` `wristS.write(30)` instead of `80°` vs `50°` in `labs/KYLEauto`), eliminating the $30^\circ$ first-grab jump.
- Scans `0° ↔ 135°` via `writeMicroseconds(544..2400)` (`0.35° / 10 ms = 35°/s`), locks onto targets in **`4..7 cm`** while treating **`1..3 cm`** as a close-proximity hold deadband, and executes the 10-stage `grabSequence()` + `returnSequence()` in `20.530 s`.

| Parameter / Aspect | `labs/KYLEauto/KYLEauto.ino` | `labs/KYLEauto_root/KYLEauto.ino` | Engineering Significance |
| :--- | :--- | :--- | :--- |
| **Waist Servo Pin (`pinWaist`)** | `D11` | `D3` | Remapped all 4 servos onto hardware PWM pins (`D3, D5, D6, D9`) in `KYLEauto_root`. |
| **Shoulder Servo Pin (`pinShoulder`)** | `D7` | `D5` | Moved from non-PWM digital pin `D7` to `D5`. |
| **Wrist Servo Pin (`pinWrist`)** | `D4` | `D6` | Moved from non-PWM digital pin `D4` to `D6`. |
| **Claw Servo Pin (`pinClaw`)** | `D5` | `D9` | Moved from `D5` to `D9`. |
| **HC-SR04 Pins (`trigPin`, `echoPin`)** | `D2` (`TRIG`), `D3` (`ECHO`) | `D10` (`TRIG`), `D11` (`ECHO`) | Freed `D3` for `waistS` by moving ultrasonic sensor to `D10/D11`. |
| **Initial State Variables (`curWr`, `curC`)** | `curWr = 80`, `curC = 90` | `curWr = 30`, `curC = 101` | **Bug Fix in `KYLEauto_root`**: In `KYLEauto`, `setup()` wrote `wristS.write(50)` while `curWr` was `80`, causing a $30^\circ$ jump on the first grab! |
| **`setup()` Home Angles (`W, S, Wr, C`)** | `70°, 15°, 50°, 90°` | `70°, 15°, 30°, 101°` | `KYLEauto_root` matches `setup()` home angles to `curWr`/`curC` and `returnSequence()` targets. |
| **`returnSequence()` End Angles (`W, S, Wr, C`)** | `70°, 15°, 50°, 101°` | `70°, 15°, 30°, 101°` | `KYLEauto_root` lowers wrist further (`30°` vs `50°`) and eliminates first-cycle state mismatch. |

---

## 2. Autonomous Execution Flowchart

```mermaid
flowchart TD
    Start([Power On / Reset]) --> Init["setup():
    Attach waistS(D3), shoulderS(D5), wristS(D6), clawS(D9)
    Move to Home: W=70°, S=15°, Wr=30°, C=101°
    delay(2000 ms)"]

    Init --> Ping["loop():
    Trigger HC-SR04 (D10 LOW 2µs, HIGH 10µs)
    duration = pulseIn(D11, HIGH, 30000)
    distance = (int)((duration * 0.034) / 2)"]

    Ping --> CheckGrab{"distance <= 7 &&
    distance > 3
    (distance in 4..7 cm)?"}

    CheckGrab -- "Yes (Object in Grab Zone)" --> Settle["delay(100 ms)"]
    Settle --> GrabSeq["grabSequence():
    1. Claw -> 170° (10 ms/deg) + delay(800)
    2. Wrist -> 140° (15 ms/deg) + delay(800)
    3. Claw -> 130° (20 ms/deg) + delay(800)
    4. Shoulder -> 100° (20 ms/deg) + delay(800)
    5. Waist -> 170° (15 ms/deg, curW=170) + delay(800)
    6. Claw -> 160° (15 ms/deg) + delay(800)"]

    GrabSeq --> RetSeq["returnSequence():
    1. Waist -> 70° (15 ms/deg) + delay(800)
    2. Shoulder -> 15° (20 ms/deg) + delay(800)
    3. Wrist -> 30° (15 ms/deg) + delay(800)
    4. Claw -> 101° (10 ms/deg)
    5. ang1 = 70.0, delay(1000)"]

    RetSeq --> ForceClear["distance = 99"]
    ForceClear --> CheckScan

    CheckGrab -- "No" --> CheckScan{"distance > 7.6 ||
    distance == 0?"}

    CheckScan -- "Yes (No Close Target)" --> Sweep["Update Waist Scan Angle:
    ang1 += 0.35 * seekDirection
    Bounce at 135° (dir = -1) and 0° (dir = +1)
    waistS.writeMicroseconds(map(ang1, 0, 180, 544, 2400))
    curW = (int)ang1"]

    CheckScan -- "No (Deadband: distance in 1..3 cm)" --> LoopWait["delay(10 ms)"]
    Sweep --> LoopWait
    LoopWait --> Ping
```

---

## 3. Complete Actuation Timeline (`grabSequence()` + `returnSequence()`)

| Phase | Step # | Joint (`Servo`) | Start Angle | Target Angle | $\|\Delta \theta\|$ | Step Period (`speed`) | Ramp Time ($\|\Delta\theta\| \times \text{speed}$) | Post-Step Pause (`motionDelay`) | Cumulative Time ($t$) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Trigger** | 0 | Ultrasonic Lock | — | — | — | — | `0 ms` | `100 ms` (settle) | `0.100 s` |
| **Grab 1** | 1 | `clawS` (Open) | `101°` | `170°` | `69°` | `10 ms/deg` | `690 ms` | `800 ms` | `1.590 s` |
| **Grab 2** | 2 | `wristS` (Extend) | `30°` | `140°` | `110°` | `15 ms/deg` | `1650 ms` | `800 ms` | `4.040 s` |
| **Grab 3** | 3 | `clawS` (Grip) | `170°` | `130°` | `40°` | `20 ms/deg` | `800 ms` | `800 ms` | `5.640 s` |
| **Grab 4** | 4 | `shoulderS` (Lift) | `15°` | `100°` | `85°` | `20 ms/deg` | `1700 ms` | `800 ms` | `8.140 s` |
| **Grab 5** | 5 | `waistS` (Swing) | `70°` | `170°` | `100°` | `15 ms/deg` | `1500 ms` | `800 ms` | `10.440 s` |
| **Grab 6** | 6 | `clawS` (Drop) | `130°` | `160°` | `30°` | `15 ms/deg` | `450 ms` | `800 ms` | `11.690 s` |
| **Return 1** | 7 | `waistS` (Center) | `170°` | `70°` | `100°` | `15 ms/deg` | `1500 ms` | `800 ms` | `13.990 s` |
| **Return 2** | 8 | `shoulderS` (Lower) | `100°` | `15°` | `85°` | `20 ms/deg` | `1700 ms` | `800 ms` | `16.490 s` |
| **Return 3** | 9 | `wristS` (Retract) | `140°` | `30°` | `110°` | `15 ms/deg` | `1650 ms` | `800 ms` | `18.940 s` |
| **Return 4** | 10 | `clawS` (Standby) | `160°` | `101°` | `59°` | `10 ms/deg` | `590 ms` | `1000 ms` (end delay) | `20.530 s` |
