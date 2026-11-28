# Mechatronics Lab 4: Motor Rotation & Reversal — Technical Diagrams

> **Live Interactive Simulator**: [Open 28BYJ-48 Stepper Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

![Motor and Stepper Control Profiles](../../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png)

---

## 1. Hardware & Firmware Specification (`mech_lab_4_motor_rotation.ino`)

`mech_lab_4_motor_rotation.ino` implements a 4-phase full-step wave-drive controller for the `28BYJ-48` stepper motor via a `ULN2003` driver board. It tracks individual steps (`stepCounter`), logs completed revolutions (`turnCounter`) over UART (`9600 baud`), and executes an automatic direction reversal after every `stop_turn = 3` revolutions with a `2000 ms` de-energized dwell interval.

| Parameter | Symbol / Variable | Value | Engineering Notes |
| :--- | :--- | :--- | :--- |
| **Coil Pin 1 (IN1)** | `motorPin1` | `Pin 9` | Phase 0 excitation (`HIGH` when `phase == 0`) |
| **Coil Pin 2 (IN2)** | `motorPin2` | `Pin 10` | Phase 1 excitation (`HIGH` when `phase == 1`) |
| **Coil Pin 3 (IN3)** | `motorPin3` | `Pin 11` | Phase 2 excitation (`HIGH` when `phase == 2`) |
| **Coil Pin 4 (IN4)** | `motorPin4` | `Pin 12` | Phase 3 excitation (`HIGH` when `phase == 3`; corrected from `motorPin5`) |
| **Step Interval** | `delayValue` | `2 ms` | `500 steps/sec` commutation rate |
| **Steps / Revolution** | `steps_per_revolution` | `2048` | `4.096 s` per revolution (`~14.65 RPM`) |
| **Reversal Threshold** | `stop_turn` | `3 revs` | `6144 steps` (`1080°` total angular travel, `12.288 s` active drive) |
| **Reversal Dwell** | `delay(2000)` | `2000 ms` | All 4 coils driven `LOW` prior to inverting `direction_rotation` |

---

## 2. Step-Counting & Bidirectional Reversal Control Flow

```mermaid
flowchart TD
    Start(["setup():<br/>Configure D9, D10, D11, D12 as OUTPUT<br/>Serial.begin(9600)"]) --> Loop(["loop() Iteration"])

    Loop --> CalcPhase["Compute Base Phase:<br/>phase = stepCounter % 4"]
    CalcPhase --> CheckDir{"direction_rotation == -1?"}
    CheckDir -- Yes --> InvertPhase["Invert Phase Order (3, 2, 1, 0):<br/>phase = (4 - 1 - phase) % 4"]
    CheckDir -- No --> DriveCoils
    InvertPhase --> DriveCoils

    DriveCoils{"Select Active Coil<br/>(Wave Drive)"}
    DriveCoils -- "phase == 0" --> P0["D9 = HIGH<br/>D10 = LOW, D11 = LOW, D12 = LOW"]
    DriveCoils -- "phase == 1" --> P1["D10 = HIGH<br/>D9 = LOW, D11 = LOW, D12 = LOW"]
    DriveCoils -- "phase == 2" --> P2["D11 = HIGH<br/>D9 = LOW, D10 = LOW, D12 = LOW"]
    DriveCoils -- "phase == 3" --> P3["D12 = HIGH<br/>D9 = LOW, D10 = LOW, D11 = LOW"]

    P0 --> StepInc["stepCounter++<br/>delay(2 ms)"]
    P1 --> StepInc
    P2 --> StepInc
    P3 --> StepInc

    StepInc --> CheckRev{"stepCounter % 2048 == 0?"}
    CheckRev -- No --> CheckTurnLimit{"turnCounter >= 3?"}
    CheckRev -- Yes --> VerifyRev["revsDone = stepCounter / 2048"]
    VerifyRev --> GuardCheck{"revsDone == turnCounter + 1?"}
    GuardCheck -- Yes --> LogTurn["turnCounter++<br/>Serial.println(turnCounter)"]
    GuardCheck -- No --> CheckTurnLimit
    LogTurn --> CheckTurnLimit

    CheckTurnLimit -- No --> Loop
    CheckTurnLimit -- Yes --> BrakeAndReverse["De-energize All Coils:<br/>D9 = LOW, D10 = LOW, D11 = LOW, D12 = LOW<br/>delay(2000 ms)<br/>direction_rotation = -direction_rotation<br/>turnCounter = 0, stepCounter = 0"]
    BrakeAndReverse --> Loop
```

---

## 3. Commutation & Serial Telemetry Timeline (1 Full Bidirectional Cycle)

```mermaid
sequenceDiagram
    autonumber
    participant MCU as Arduino Uno Loop
    participant ULN as ULN2003 Driver (D9-D12)
    participant SER as UART Serial Monitor (9600 baud)

    Note over MCU,ULN: Forward Phase: direction_rotation = +1 (Phase Sequence: 0 → 1 → 2 → 3)
    MCU->>ULN: Steps 1..2048 (2 ms/step = 4.096 s)
    MCU->>SER: Serial.println("1") [turnCounter = 1]
    MCU->>ULN: Steps 2049..4096 (4.096 s)
    MCU->>SER: Serial.println("2") [turnCounter = 2]
    MCU->>ULN: Steps 4097..6144 (4.096 s)
    MCU->>SER: Serial.println("3") [turnCounter = 3]

    Note over MCU,ULN: Reversal Dwell (turnCounter >= stop_turn)
    MCU->>ULN: D9=LOW, D10=LOW, D11=LOW, D12=LOW
    MCU->>MCU: delay(2000 ms), direction_rotation = -1, reset counters

    Note over MCU,ULN: Reverse Phase: direction_rotation = -1 (Phase Sequence: 3 → 2 → 1 → 0)
    MCU->>ULN: Steps 1..2048 (2 ms/step = 4.096 s)
    MCU->>SER: Serial.println("1") [turnCounter = 1]
    MCU->>ULN: Steps 2049..4096 (4.096 s)
    MCU->>SER: Serial.println("2") [turnCounter = 2]
    MCU->>ULN: Steps 4097..6144 (4.096 s)
    MCU->>SER: Serial.println("3") [turnCounter = 3]

    Note over MCU,ULN: Reversal Dwell
    MCU->>ULN: D9=LOW, D10=LOW, D11=LOW, D12=LOW
    MCU->>MCU: delay(2000 ms), direction_rotation = +1, reset counters
```
