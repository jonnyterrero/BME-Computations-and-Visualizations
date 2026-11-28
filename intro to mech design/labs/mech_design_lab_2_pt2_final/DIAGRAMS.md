# Lab 2 (`mech_design_lab_2_pt2_final`) — Multi-Part Progression, Ultrasonic Servo Logic & Bug Fixes

## 1. Overview & Sketch Inventory

The `mech_design_lab_2_pt2_final/` directory contains **6 sketches** spanning two subsystems:
1. **Subsystem A — PWM & Potentiometer LED Control Progression (`pt2` $\rightarrow$ `pt3` $\rightarrow$ `pt1`)**:
   - `mech-design-lab2-pt2.ino`: Autonomous 4-LED synchronous triangle-wave PWM pulse capped at 4V (`MAX_PWM_VALUE = 204`, no potentiometer).
   - `mech-design-lab2-pt3.ino`: Direct proportional potentiometer-to-PWM brightness control across all 4 LEDs (`map(potValue, 0, 1023, 0, 255)`).
   - `mech_design_lab_2_pt1.ino`: Hybrid controller combining continuous proportional PWM on the Yellow LED (`0–255` across `0–5V`) with the 4V (`ADC = 819`) threshold comparator switching between steady Green ($<4\text{V}$) and alternating Red/Blue ($\ge 4\text{V}$).
2. **Subsystem B — HC-SR04 Ultrasonic Distance Sensor + Servo + Traffic-Light LEDs (`incomplete` $\rightarrow$ `incomplete_2` $\rightarrow$ `pt2_final`)**:
   - `mechlab2pt_2_incomplete.ino`: Initial ultrasonic + servo sketch containing a fatal compile error (`myservo.write(0,180);`).
   - `mech_lab_2_pt2_incomplete_2.ino`: Fixes the compile error (`myservo.write(90);`) and aligns the $>20\text{ cm}$ angle targets, but lacks continuous servo sweeping in the $<10\text{ cm}$ hazard zone.
   - `mech_design_lab_2_pt2_final.ino`: Complete implementation adding stateful incremental sweep logic (`sweepAngle`, `sweepStep`) so the servo sweeps $0^\circ \leftrightarrow 180^\circ$ while the Red LED blinks when `distance < 10.0 cm`.

| Sketch Path | Subsystem | Status | Primary Behavior |
| :--- | :--- | :--- | :--- |
| `mech-design-lab2-pt2/mech-design-lab2-pt2.ino` | A (PWM LEDs) | **Working** | 4 LEDs pulse `0 <-> 204` (4V max) in unison (`fadeAmount = 5`, `pulseDelay = 30 ms`). |
| `mech-design-lab2-pt3/mech-design-lab2-pt3.ino` | A (PWM LEDs) | **Working** | `A0` pot linearly controls brightness (`0–255`) of all 4 LEDs (`D3, D5, D6, D9`). |
| `mech_design_lab_2_pt1/mech_design_lab_2_pt1.ino` | A (PWM LEDs) | **Working** | Yellow (`D9`) scales linearly with `A0`; Green (`D6`) ON $<4\text{V}$; Red/Blue (`D3/D5`) alternate at `250 ms` $\ge 4\text{V}$. |
| `mechlab2pt_2_incomplete/mechlab2pt_2_incomplete.ino` | B (Ultrasonic+Servo) | **Broken (No Compile)** | Calls `myservo.write(0,180);` on line 74 (invalid 2-argument call to `Servo::write`). |
| `mech_lab_2_pt2_incomplete_2/mech_lab_2_pt2_incomplete_2.ino` | B (Ultrasonic+Servo) | **Incomplete Behavior** | Compiles (`myservo.write(90)`), but `<10 cm` holds static `90°` instead of sweeping `0°–180°`. |
| `mech_design_lab_2_pt2_final.ino` | B (Ultrasonic+Servo) | **Final Working** | Full 4-zone ultrasonic distance state machine with `<10 cm` incremental servo sweep (`0° <-> 180°`). |

---

## 2. Hardware Pinout Tables

### 2.1 Subsystem A: 4-Channel PWM & Potentiometer (`pt1`, `pt2`, `pt3`)

| Component | Pin | Mode | `mech-design-lab2-pt2.ino` | `mech-design-lab2-pt3.ino` | `mech_design_lab_2_pt1.ino` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Potentiometer** | `A0` | `INPUT` | Not connected / unused | `map(potValue, 0, 1023, 0, 255)` | Threshold `819` (4V) + Yellow dimmer |
| **Red LED** | `D3` (PWM) | `OUTPUT` | Triangle wave `0..204` | Proportional `pwmValue` (`0..255`) | `0` ($<4\text{V}$); `250 ms` alt flash ($\ge 4\text{V}$) |
| **Blue LED** | `D5` (PWM) | `OUTPUT` | Triangle wave `0..204` | Proportional `pwmValue` (`0..255`) | `0` ($<4\text{V}$); `250 ms` alt flash ($\ge 4\text{V}$) |
| **Green LED** | `D6` (PWM) | `OUTPUT` | Triangle wave `0..204` | Proportional `pwmValue` (`0..255`) | `255` ($<4\text{V}$); `0` ($\ge 4\text{V}$) |
| **Yellow LED** | `D9` (PWM) | `OUTPUT` | Triangle wave `0..204` | Proportional `pwmValue` (`0..255`) | Continuous `map(potValue, 0, 1023, 0, 255)` |

### 2.2 Subsystem B: Ultrasonic Sensor + Servo + LEDs (`mech_design_lab_2_pt2_final.ino`)

| Component | Arduino Pin | Direction | Signal / Timing Details |
| :--- | :--- | :--- | :--- |
| **HC-SR04 `TRIG`** | `D12` (`trigPin`) | `OUTPUT` | `2 µs` `LOW` settle $\rightarrow$ `10 µs` `HIGH` trigger pulse $\rightarrow$ `LOW` |
| **HC-SR04 `ECHO`** | `D13` (`echoPin`) | `INPUT` | `duration = pulseIn(echoPin, HIGH)` ($\mu\text{s}$); `distance = (duration * 0.034) / 2` ($\text{cm}$) |
| **Red LED** | `D2` (`redLed`) | `OUTPUT` | Active in Zone 1 (`distance < 10.0 cm`): blinks via `blinkState` |
| **Yellow LED** | `D3` (`yellowLed`) | `OUTPUT` | Active in Zone 2 (`10.0 <= distance < 20.0 cm`): blinks via `blinkState` |
| **Green LED** | `D4` (`greenLed`) | `OUTPUT` | Active in Zone 4 (`distance >= 30.0 cm`): steady `HIGH` |
| **Standard Servo** | `D9` (`myservo`) | `OUTPUT` (Servo) | Zone 1: sweeps `0° <-> 180°`; Zone 2: `180°`; Zone 3 (`20–30 cm`) & Zone 4 (`>=30 cm`): `90°` |

---

## 3. Control Flowcharts

### 3.1 Subsystem A Progression (`pt2` $\rightarrow$ `pt3` $\rightarrow$ `pt1`)

```mermaid
flowchart LR
    subgraph Pt2["mech-design-lab2-pt2.ino (Open-Loop Pulse)"]
        P2_Loop["All 4 LEDs (D3,D5,D6,D9)
        analogWrite(brightness)"] --> P2_Step["brightness += fadeAmount (±5)
        Reverse at 0 and 204 (4.0V)
        delay(30 ms)"]
    end

    subgraph Pt3["mech-design-lab2-pt3.ino (Closed-Loop Dimmer)"]
        P3_Read["potValue = analogRead(A0)
        pwmValue = map(0..1023 -> 0..255)"] --> P3_Write["All 4 LEDs (D3,D5,D6,D9)
        analogWrite(pwmValue)
        delay(10 ms)"]
    end

    subgraph Pt1["mech_design_lab_2_pt1.ino (Hybrid Dimmer + 4V Comparator)"]
        P1_Read["potValue = analogRead(A0)
        yellowBrightness = map(0..1023 -> 0..255)
        analogWrite(D9, yellowBrightness)"] --> P1_Cmp{"potValue < 819
        (< 4.0 V)?"}
        P1_Cmp -- "Yes" --> P1_Low["D6 (Green) = 255
        D3 (Red) = 0, D5 (Blue) = 0"]
        P1_Cmp -- "No" --> P1_High["D6 (Green) = 0
        D3 & D5 alternate every 250 ms"]
    end

    Pt2 ==> Pt3 ==> Pt1
```

### 3.2 Subsystem B Final Execution Flow (`mech_design_lab_2_pt2_final.ino`)

```mermaid
flowchart TD
    Start([setup: Attach Servo D9 at 90°, Configure Pins]) --> Trig["Trigger HC-SR04:
    D12 LOW (2µs) -> HIGH (10µs) -> LOW
    duration = pulseIn(D13, HIGH)
    distance = (duration * 0.034) / 2"]
    Trig --> BlinkCheck{"millis() - lastBlinkTime
    >= 300 ms?"}
    BlinkCheck -- "Yes (Every 450ms loop)" --> FlipBlink["lastBlinkTime = now
    blinkState = !blinkState"]
    BlinkCheck -- "No" --> ClearLEDs
    FlipBlink --> ClearLEDs["Clear all LEDs:
    D2 (Red) = LOW, D3 (Yellow) = LOW, D4 (Green) = LOW"]

    ClearLEDs --> Z1{"distance < 10.0 cm?"}
    Z1 -- "Yes (Zone 1: Hazard)" --> ActZ1["D2 (Red) = blinkState
    sweepAngle += sweepStep
    Clamp at 180° (sweepStep = -10)
    Clamp at 0° (sweepStep = +10)
    myservo.write(sweepAngle)"]

    Z1 -- "No" --> Z2{"distance < 20.0 cm?"}
    Z2 -- "Yes (Zone 2: Warning)" --> ActZ2["D3 (Yellow) = blinkState
    myservo.write(180)"]

    Z2 -- "No" --> Z4{"distance >= 30.0 cm?"}
    Z4 -- "Yes (Zone 4: Safe)" --> ActZ4["D4 (Green) = HIGH
    myservo.write(90)"]

    Z4 -- "No (Zone 3: 20.0–29.9 cm Deadband)" --> ActZ3["All LEDs remain LOW
    myservo.write(90)"]

    ActZ1 --> Wait["delay(450)"]
    ActZ2 --> Wait
    ActZ4 --> Wait
    ActZ3 --> Wait
    Wait --> Trig
```

---

## 4. Ultrasonic Distance Zones & Timing Sequence (`mech_design_lab_2_pt2_final.ino`)

> **Timing Note**: Although `BLINK_INTERVAL_MS` is set to `300 ms`, the end of `loop()` executes a blocking `delay(450)`. Because $450\text{ ms} \ge 300\text{ ms}$, the condition `now - lastBlinkTime >= 300` evaluates to `true` on **every** iteration of `loop()`, making the effective LED blink toggle interval and servo step interval equal to `~450 ms` ($\approx 1.11\text{ Hz}$).

```mermaid
sequenceDiagram
    participant Env as Target Distance (cm)
    participant US as HC-SR04 (D12/D13)
    participant LEDs as LEDs (D2=R, D3=Y, D4=G)
    participant Srv as Servo (D9)

    Note over Env,Srv: Zone 4: Safe Range (distance >= 30.0 cm)
    Env->>US: Echo returns (distance = 35.0 cm)
    US->>LEDs: D4 (Green) = HIGH, D2/D3 = LOW
    US->>Srv: myservo.write(90°)

    Note over Env,Srv: Zone 3: Deadband Range (20.0 <= distance < 30.0 cm)
    Env->>US: Echo returns (distance = 24.5 cm)
    US->>LEDs: D2 = LOW, D3 = LOW, D4 = LOW (All OFF)
    US->>Srv: myservo.write(90°)

    Note over Env,Srv: Zone 2: Warning Range (10.0 <= distance < 20.0 cm)
    Env->>US: Echo returns (distance = 15.0 cm) [Loop k]
    US->>LEDs: D3 (Yellow) = HIGH (blinkState=1)
    US->>Srv: myservo.write(180°)
    Env->>US: Echo returns (distance = 15.0 cm) [Loop k+1, +450 ms]
    US->>LEDs: D3 (Yellow) = LOW (blinkState=0)
    US->>Srv: myservo.write(180°)

    Note over Env,Srv: Zone 1: Critical Range (distance < 10.0 cm)
    Env->>US: Echo returns (distance = 6.0 cm) [Entry Loop]
    US->>LEDs: D2 (Red) = HIGH (blinkState=1)
    Note right of Srv: sweepAngle: 0 + 180 -> 180°, sweepStep = -10
    US->>Srv: myservo.write(180°)
    Env->>US: Echo returns (distance = 6.0 cm) [+450 ms]
    US->>LEDs: D2 (Red) = LOW (blinkState=0)
    Note right of Srv: sweepAngle: 180 - 10 -> 170°
    US->>Srv: myservo.write(170°)
```

---

## 5. Evolution Diff: Ultrasonic Servo Sketches

| Feature / Distance Zone | `mechlab2pt_2_incomplete.ino` | `mech_lab_2_pt2_incomplete_2.ino` | `mech_design_lab_2_pt2_final.ino` |
| :--- | :--- | :--- | :--- |
| **Compilation Status** | ❌ **Fails** (`myservo.write(0,180)` too many arguments) | ✅ **Compiles** | ✅ **Compiles** |
| **Zone 1 (`< 10 cm`)** | Red blinks; `myservo.write(0,180)` (invalid syntax) | Red blinks; `myservo.write(90)` (static, no sweep) | Red blinks; incremental `0° <-> 180°` sweep (`±10°/tick`) |
| **Zone 2 (`10–20 cm`)** | Yellow blinks; `myservo.write(90)` | Yellow blinks; `myservo.write(180)` | Yellow blinks; `myservo.write(180)` (`SERVO_MAX`) |
| **Zone 3 (`20–30 cm`)** | All LEDs OFF; `myservo.write(90)` | All LEDs OFF; `myservo.write(90)` | All LEDs OFF; `myservo.write(90)` |
| **Zone 4 (`>= 30 cm`)** | Green ON; `myservo.write(180)` | Green ON; `myservo.write(90)` | Green ON; `myservo.write(90)` |
