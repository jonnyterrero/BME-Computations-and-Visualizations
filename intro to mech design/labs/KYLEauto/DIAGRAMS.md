# `KYLEauto` (`labs/KYLEauto` & `labs/KYLEauto_root`) — 4-DOF Autonomous Robotic Arm Architecture & Timeline

## 1. System Overview & Variant Comparison

`KYLEauto.ino` implements an autonomous **seek-and-retrieve state machine** for a **4-DOF servo robotic arm** (Waist, Shoulder, Wrist, Claw) equipped with an **HC-SR04 ultrasonic rangefinder**:
- During **Seek Mode**, the waist servo continuously scans between $0^\circ$ and $135^\circ$ using sub-degree floating-point increments (`sweepSpeed = 0.35°` per `10 ms` tick $\approx 35^\circ/\text{s}$) mapped to microsecond PWM pulses (`544–2400 µs`).
- When an object is detected within the **Target Acquisition Window** (`3 < distance <= 7 cm`, i.e., integer distances `4, 5, 6, 7 cm`), the controller halts scanning and executes a 6-stage interpolated `grabSequence()` followed by a 4-stage `returnSequence()` using a blocking velocity-profiled helper `softMove(Servo &s, int &currentPos, int targetPos, int speed)`.

### Evolution Between `labs/KYLEauto/KYLEauto.ino` and `labs/KYLEauto_root/KYLEauto.ino`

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

## 2. Hardware Pinout & Joint Configuration Table

| Joint / Sensor | Servo Object | `KYLEauto` Pin | `KYLEauto_root` Pin | Home Angle (`root` / `KYLEauto`) | Actuation Range in Code | Step Delay (`softMove` `speed`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Waist (Base Yaw)** | `waistS` | `D11` | `D3` | `70°` | Scan: `0°–135°` (`544–2400 µs`); Drop: `170°` | `15 ms/deg` ($66.7^\circ/\text{s}$) |
| **Shoulder (Pitch)** | `shoulderS` | `D7` | `D5` | `15°` | Home: `15°` $\leftrightarrow$ Lift: `100°` | `20 ms/deg` ($50.0^\circ/\text{s}$) |
| **Wrist (Pitch/Roll)** | `wristS` | `D4` | `D6` | `30°` / `50°` | Home: `30°` (`50°`) $\leftrightarrow$ Extend: `140°` | `15 ms/deg` ($66.7^\circ/\text{s}$) |
| **Claw (End-Effector)** | `clawS` | `D5` | `D9` | `101°` / `90°` | Standby: `101°`, Open: `170°`, Grip: `130°`, Drop: `160°` | `10–20 ms/deg` ($50–100^\circ/\text{s}$) |
| **Ultrasonic `TRIG`** | — | `D2` | `D10` | `LOW` | `10 µs` `HIGH` trigger pulse | Polled every `10 ms` during scan |
| **Ultrasonic `ECHO`** | — | `D3` | `D11` | `INPUT` | `pulseIn(echoPin, HIGH, 30000)` (`30 ms` timeout) | Maps duration to `int distance` (cm) |

---

## 3. Autonomous Execution Flowchart

```mermaid
flowchart TD
    Start([Power On / Reset]) --> Init["setup():
    Attach waistS, shoulderS, wristS, clawS
    Move to Home: W=70°, S=15°, Wr=30°(50°), C=101°(90°)
    delay(2000 ms)"]

    Init --> Ping["loop():
    Trigger HC-SR04 (2µs LOW, 10µs HIGH)
    duration = pulseIn(echoPin, HIGH, 30000)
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
    3. Wrist -> 30°/50° (15 ms/deg) + delay(800)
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

> **Deadband Note**: Because `distance` is stored as an `int`, readings of `1, 2, or 3 cm` evaluate to `false` for `distance <= 7 && distance > 3` and also `false` for `distance > 7.6 || distance == 0`. In that `1–3 cm` close-proximity band, the waist safely holds its current angle without advancing the scan or triggering a collision-prone grab.

---

## 4. Complete Actuation Timeline (`grabSequence()` + `returnSequence()`)

Assuming target detection occurs while the waist is at its nominal center angle (`ang1 = 70°`) in `KYLEauto_root.ino`, the exact deterministic duration of each stage is governed by:
$$\Delta t_{\text{stage}} = |\theta_{\text{target}} - \theta_{\text{current}}| \times t_{\text{step}} + t_{\text{motionDelay}}$$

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

```mermaid
sequenceDiagram
    participant US as HC-SR04 Sensor
    participant W as waistS (Yaw)
    participant S as shoulderS (Lift)
    participant Wr as wristS (Pitch)
    participant C as clawS (Gripper)

    Note over US,C: State 1: Active Scanning (distance >= 8 cm or 0 cm)
    loop Every 10 ms while distance > 7.6 or == 0
        US->>W: ang1 += 0.35 * seekDirection (0° <-> 135° via writeMicroseconds)
    end

    Note over US,C: State 2: Target Lock (distance in 4..7 cm) -> grabSequence()
    US->>C: Target Lock! delay(100 ms)
    C->>C: 1. Open Claw: 101° -> 170° (690 ms) + delay(800 ms)
    Wr->>Wr: 2. Extend Wrist: 30° -> 140° (1650 ms) + delay(800 ms)
    C->>C: 3. Close Claw (Grip): 170° -> 130° (800 ms) + delay(800 ms)
    S->>S: 4. Lift Shoulder: 15° -> 100° (1700 ms) + delay(800 ms)
    W->>W: 5. Rotate Waist to Drop Zone: ang1 -> 170° (1500 ms) + delay(800 ms)
    C->>C: 6. Release Claw (Drop): 130° -> 160° (450 ms) + delay(800 ms)

    Note over US,C: State 3: Homing -> returnSequence()
    W->>W: 7. Return Waist: 170° -> 70° (1500 ms) + delay(800 ms)
    S->>S: 8. Lower Shoulder: 100° -> 15° (1700 ms) + delay(800 ms)
    Wr->>Wr: 9. Retract Wrist: 140° -> 30° (1650 ms) + delay(800 ms)
    C->>C: 10. Reset Claw: 160° -> 101° (590 ms) + delay(1000 ms)
    Note over US,C: Set ang1 = 70°, distance = 99 -> Resume Scanning
```
