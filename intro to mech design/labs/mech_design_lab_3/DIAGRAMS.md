# Lab 3 (`mech_design_lab_3`) — 28BYJ-48 Stepper Motor Control & `for`-Loop Refactoring

## 1. Overview & Sketch Comparison

The `mech_design_lab_3/` directory contains two implementations of a bidirectional multi-revolution controller for the **28BYJ-48 5V unipolar stepper motor** driven via a **ULN2003 Darlington transistor array** on pins `D9, D10, D11, D12`:
1. **`mech_design_lab_3.ino` (Lookup-Table Half-Step + Modular `runOneRevolution` Function)**:
   - Uses an explicit 8-state **half-step** excitation table (`STEP_SEQ[8][4]`) that alternates between single-coil and dual-coil excitation.
   - Executes blocking outer `for` loops (`REVOLUTIONS_EACH_WAY = 3`) calling `runOneRevolution(1)` and `runOneRevolution(-1)` (`2048` steps each at `delayValue = 2 ms`), and explicitly de-energizes all coils (`allPinsLow()`) before each `2000 ms` direction-change pause.
2. **`mech_design_lab_3_forloop/mech_design_lab_3_forloop.ino` (Modulo Wave-Drive + Stateful Loop Counter)**:
   - Replaces the 2D lookup table with a compact inner `for (int i = 0; i < 4; i++)` loop that activates a single pin whenever `i == stepCounter % 4` (**4-state wave-drive / full-step single-coil excitation**).
   - Tracks cumulative steps via `stepCounter` (`0` $\rightarrow$ `6144` $\rightarrow$ `0`) and revolutions via `turnCounter` (`0` $\rightarrow$ `3` $\rightarrow$ `0`), logging each completed revolution over UART (`Serial.println(turnCounter)`).

| Attribute | `mech_design_lab_3.ino` | `mech_design_lab_3_forloop.ino` | Engineering Trade-Off |
| :--- | :--- | :--- | :--- |
| **Excitation Mode** | 8-phase Half-Step (`STEP_SEQ[8][4]`) | 4-phase Wave-Drive (`i == stepCounter % 4`) | Half-step yields smoother motion and higher torque during dual-coil phases; wave-drive uses minimal code and lower average current. |
| **Physical Angle for 2048 Steps** | $180^\circ$ on standard 1:64 28BYJ-48 ($4096\text{ half-steps/rev}$) or $360^\circ$ on 1:32 variant | $360^\circ$ full-step on standard 1:64 28BYJ-48 ($2048\text{ full-steps/rev}$) | In full-step/wave mode, $32\text{ rotor steps} \times 64\text{ gear ratio} = 2048\text{ steps/rev}$ is exact for 360°. |
| **Coil State During 2s Pause** | All coils `LOW` (`allPinsLow()`) | Last active coil stays `HIGH` (`pins[3]` at top, `pins[0]` at bottom) | `allPinsLow()` eliminates thermal dissipation during pause; keeping one coil `HIGH` maintains holding detent torque. |
| **Serial Telemetry** | None | `Serial.println(turnCounter)` after each revolution | `forloop` variant provides live revolution count feedback at `9600 baud`. |

---

## 2. Hardware Pinout Table (28BYJ-48 + ULN2003 Driver)

| Arduino Pin | Variable (`mech_design_lab_3.ino`) | Array Entry (`forloop.ino`) | ULN2003 Input | Motor Coil Phase |
| :--- | :--- | :--- | :--- | :--- |
| **Digital Pin `9`** | `motorPin1 = 9` | `pins[0] = 9` | `IN1` | Coil A (Blue wire) |
| **Digital Pin `10`** | `motorPin2 = 10` | `pins[1] = 10` | `IN2` | Coil B (Pink wire) |
| **Digital Pin `11`** | `motorPin3 = 11` | `pins[2] = 11` | `IN3` | Coil C (Yellow wire) |
| **Digital Pin `12`** | `motorPin4 = 12` | `pins[3] = 12` | `IN4` | Coil D (Orange wire) |
| **5V / GND** | External 5V Supply / Common GND | External 5V Supply / Common GND | `VCC` / `GND` | Center-tap Red wire (+5V) |

---

## 3. Control Flowcharts

### 3.1 Modular Half-Step Architecture (`mech_design_lab_3.ino`)

```mermaid
flowchart TD
    Start([setup: Set D9, D10, D11, D12 as OUTPUT]) --> FwdLoop["Forward Pass:
    for rev = 0 to 2 (3 Revolutions)"]
    FwdLoop --> RunFwd["runOneRevolution(dir = +1):
    for s = 0 to 2047 (2048 steps):
    Write STEP_SEQ[stepPhase][0..3] to D9..D12
    delay(2 ms)
    stepPhase = (stepPhase + 1) % 8"]
    RunFwd --> Pause1["allPinsLow() (D9..D12 = LOW)
    delay(2000 ms)"]
    Pause1 --> RevLoop["Reverse Pass:
    for rev = 0 to 2 (3 Revolutions)"]
    RevLoop --> RunRev["runOneRevolution(dir = -1):
    for s = 0 to 2047 (2048 steps):
    Write STEP_SEQ[stepPhase][0..3] to D9..D12
    delay(2 ms)
    stepPhase = (stepPhase - 1 < 0) ? 7 : stepPhase - 1"]
    RunRev --> Pause2["allPinsLow() (D9..D12 = LOW)
    delay(2000 ms)"]
    Pause2 --> FwdLoop
```

### 3.2 Modulo Wave-Drive Counter Architecture (`mech_design_lab_3_forloop.ino`)

```mermaid
flowchart TD
    Start(["setup():
    for i=0..3 pinMode(pins[i], OUTPUT)
    Serial.begin(9600)"]) --> CheckDir{"direction == 1?"}

    CheckDir -- "Yes (Forward)" --> FwdCoils["for i = 0..3:
    pins[i] = (i == stepCounter % 4) ? HIGH : LOW
    stepCounter++
    delay(2 ms)"]
    FwdCoils --> CheckFwdRev{"stepCounter >=
    2048 * (turnCounter + 1)?"}
    CheckFwdRev -- "No" --> CheckDir
    CheckFwdRev -- "Yes" --> IncTurn["turnCounter++
    Serial.println(turnCounter)"]
    IncTurn --> CheckStopFwd{"turnCounter >= 3?"}
    CheckStopFwd -- "No" --> CheckDir
    CheckStopFwd -- "Yes (At step 6144)" --> FlipToRev["delay(2000 ms)
    direction = 0"]
    FlipToRev --> CheckDir

    CheckDir -- "No (Reverse: direction == 0)" --> RevCoils["for i = 0..3:
    pins[i] = (i == stepCounter % 4) ? HIGH : LOW
    stepCounter--
    delay(2 ms)"]
    RevCoils --> CheckRevTurn{"stepCounter <=
    2048 * (turnCounter - 1)?"}
    CheckRevTurn -- "No" --> CheckDir
    CheckRevTurn -- "Yes" --> DecTurn["turnCounter--
    Serial.println(turnCounter)"]
    DecTurn --> CheckStopRev{"turnCounter <= 0?"}
    CheckStopRev -- "No" --> CheckDir
    CheckStopRev -- "Yes (At step 0)" --> FlipToFwd["delay(2000 ms)
    direction = 1"]
    FlipToFwd --> CheckDir
```

---

## 4. Coil Excitation & Motion Timing Sequence

### 4.1 Macro Motion Cycle (`28.576 s` Full Period)

Both sketches execute the same macro timing cycle:
- **Forward Motion**: $3 \times 2048\text{ steps} \times 2\text{ ms/step} = 6144\text{ steps} = 12,288\text{ ms}$ ($12.288\text{ s}$)
- **Dwell 1**: $2,000\text{ ms}$ ($2.0\text{ s}$)
- **Reverse Motion**: $3 \times 2048\text{ steps} \times 2\text{ ms/step} = 6144\text{ steps} = 12,288\text{ ms}$ ($12.288\text{ s}$)
- **Dwell 2**: $2,000\text{ ms}$ ($2.0\text{ s}$)
- **Total Cycle Period**: $24.576\text{ s active stepping} + 4.000\text{ s dwell} = 28.576\text{ s}$

```mermaid
sequenceDiagram
    participant Loop as Arduino Controller
    participant Coils as ULN2003 (D9, D10, D11, D12)
    participant UART as Serial Monitor (9600 baud)

    Note over Loop,UART: t = 0.000 s — Start Forward Rotation (dir = +1)
    Loop->>Coils: Steps 0..2047 (2 ms/step = 4.096 s)
    Loop->>UART: turnCounter = 1 (at t = 4.096 s)
    Loop->>Coils: Steps 2048..4095 (4.096 s)
    Loop->>UART: turnCounter = 2 (at t = 8.192 s)
    Loop->>Coils: Steps 4096..6143 (4.096 s)
    Loop->>UART: turnCounter = 3 (at t = 12.288 s)

    Note over Loop,UART: t = 12.288 s to 14.288 s — Forward-to-Reverse Pause (2.0 s)
    Loop->>Coils: Hold Pause (allPinsLow in base / D12 HIGH in forloop)

    Note over Loop,UART: t = 14.288 s — Start Reverse Rotation (dir = -1 / 0)
    Loop->>Coils: Steps 6144..4097 (4.096 s reverse)
    Loop->>UART: turnCounter = 2 (at t = 18.384 s)
    Loop->>Coils: Steps 4096..2049 (4.096 s reverse)
    Loop->>UART: turnCounter = 1 (at t = 22.480 s)
    Loop->>Coils: Steps 2048..1 (4.096 s reverse)
    Loop->>UART: turnCounter = 0 (at t = 26.576 s)

    Note over Loop,UART: t = 26.576 s to 28.576 s — Reverse-to-Forward Pause (2.0 s)
    Loop->>Coils: Hold Pause (allPinsLow in base / D9 HIGH in forloop)
```

### 4.2 Micro-Step Phase Comparison: 8-Phase Half-Step vs. 4-Phase Wave-Drive

| Step Index (`s`) | `mech_design_lab_3.ino` (`STEP_SEQ[s % 8]`: `D9,D10,D11,D12`) | `mech_design_lab_3_forloop.ino` (`s % 4`: `D9,D10,D11,D12`) |
| :---: | :---: | :---: |
| **0** | `1, 0, 0, 0` (Coil A only) | `1, 0, 0, 0` (Coil A only) |
| **1** | `1, 1, 0, 0` (Coils A + B) | `0, 1, 0, 0` (Coil B only) |
| **2** | `0, 1, 0, 0` (Coil B only) | `0, 0, 1, 0` (Coil C only) |
| **3** | `0, 1, 1, 0` (Coils B + C) | `0, 0, 0, 1` (Coil D only) |
| **4** | `0, 0, 1, 0` (Coil C only) | `1, 0, 0, 0` (Coil A — repeats) |
| **5** | `0, 0, 1, 1` (Coils C + D) | `0, 1, 0, 0` (Coil B) |
| **6** | `0, 0, 0, 1` (Coil D only) | `0, 0, 1, 0` (Coil C) |
| **7** | `1, 0, 0, 1` (Coils D + A) | `0, 0, 0, 1` (Coil D) |
