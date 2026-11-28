# Final Project — Mechatronic Ball-Sorting Robotic Arm Architecture & Diagrams

> **Live Interactive Simulator**: [Open Ball-Sorting FSM, Turret & 3D RGB Classifier Simulator (`ball-sort-fsm.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

This document provides the complete architectural diagrams, hardware pinout mappings, finite state machines (FSMs), sequence flows, and version evolution tables across all sketches in the **Final Project** scope (`final-project/` and `final_project_final_code/`).

---

## High-Resolution Engineering Diagrams (`180 DPI`)

### 1. Integrated 3-Phase Audit, Feasibility & 4-Step Swap-Repair FSM Architecture
![Final Project FSM Architecture](../visuals/final-project/final_project_fsm_architecture.png)

### 2. Multi-Axis 4-DOF Servo Trajectory Profiles Across Sorting Stations
![Final Project Servo Trajectories](../visuals/final-project/final_project_servo_trajectories.png)

### 3. Active RGB Optical Reflectance Pipeline & 3D Euclidean Nearest-Neighbor Classifier
![Final Project Color Sensor Pipeline](../visuals/final-project/final_project_color_sensor_pipeline.png)

---

## 1. Finite State Machine (FSM) Architectures (`stateDiagram-v2`)

### 1A. Integrated Audit, Feasibility & Swap-Repair System (`ball_sort_integrated.ino` / `final_project_final_code.ino` / `testfinal_code1.ino`)

The culminating integrated system operates as an interactive serial command dispatcher coupled with a deterministic 3-phase **Audit → Feasibility → Swap-Repair** execution engine and EEPROM-persisted 7-station pose/color calibration.

```mermaid
stateDiagram-v2
    [*] --> BOOT_INIT : Power On / setup()

    state BOOT_INIT {
        [*] --> CHECK_EEPROM
        CHECK_EEPROM --> LOADED_CAL : magic == 0xB011C0DE (v2) or 0xB011C0E2
        CHECK_EEPROM --> UNCALIBRATED : magic mismatch
        LOADED_CAL --> MOVE_HOME_POSE : elbow=90°, forearm=90°, wrist=90°, hand=OPEN
        UNCALIBRATED --> MOVE_HOME_POSE : Default Pose (90°, 90°, 90°, OPEN)
    }

    BOOT_INIT --> SERIAL_IDLE : Serial Ready (9600 baud)

    state SERIAL_IDLE {
        [*] --> WAIT_CMD : Listen on UART RX
    }

    SERIAL_IDLE --> CAL_COLORS : cmd == 't' / 'T'
    SERIAL_IDLE --> CAL_ARM_POSES : cmd == 'a' / 'A'
    SERIAL_IDLE --> SET_TARGET_SEQ : cmd == 's' / 'S'
    SERIAL_IDLE --> DIAGNOSTICS : cmd == 'v','h','p','x','j','z','?'
    SERIAL_IDLE --> PHASE_1_AUDIT : cmd == 'r' / 'R' (calibrated && armCalibrated && targetSet)

    state CAL_COLORS {
        [*] --> PROMPT_BALL : i = 0..4 (Yellow, Green, Red, Blue, No Ball)
        PROMPT_BALL --> RGB_SCAN : User presses Enter
        RGB_SCAN --> SAVE_REF : G(300ms)->R(300ms)->B(300ms), 10x5ms ADC avg on A3
        SAVE_REF --> PROMPT_BALL : i < 4
        SAVE_REF --> WRITE_EEPROM_COLOR : i == 4 (calibrated = true)
    }
    CAL_COLORS --> SERIAL_IDLE : EEPROM.put(0, config)

    state CAL_ARM_POSES {
        [*] --> JOG_JOINTS : e/E, f/F, w/W, g/G (+/-5°), o/c (Open/Close)
        JOG_JOINTS --> SAVE_STATION : 's' saves Pose [DispenserPick, Sensor, DispenserRet, Spot1..Spot4]
        SAVE_STATION --> JOG_JOINTS : Next Station
        SAVE_STATION --> WRITE_EEPROM_ARM : All 7 stations saved (armCalibrated = true)
    }
    CAL_ARM_POSES --> SERIAL_IDLE : EEPROM.put(0, config)

    state SET_TARGET_SEQ {
        [*] --> READ_4_CHARS : Parse 4 chars in {Y, G, R, B} (60s timeout)
        READ_4_CHARS --> VALIDATE_SEQ : Map to targetColor[0..3]
    }
    SET_TARGET_SEQ --> SERIAL_IDLE : targetSet = true

    DIAGNOSTICS --> SERIAL_IDLE : Print status / servo test complete

    state PHASE_1_AUDIT {
        [*] --> CHECK_SPOT_PRESENCE : Loop i = 0..3 (A0, A1, A2, A4 > 500)
        CHECK_SPOT_PRESENCE --> ABORT_CYCLE : analogRead <= 500 (Spot Empty!)
        CHECK_SPOT_PRESENCE --> PICK_FROM_SPOT : Spot Occupied
        PICK_FROM_SPOT --> PLACE_ON_SENSOR : Move holderPose[i] -> sensorPose
        PLACE_ON_SENSOR --> SCAN_STABLE_AUDIT : 3 consecutive 3D Euclidean matches + 7-seg output
        SCAN_STABLE_AUDIT --> RESTORE_TO_SPOT : scanned < 4 (Record holderColor[i])
        SCAN_STABLE_AUDIT --> ABORT_RESTORE : scanned == COLOR_NONE (4)
        ABORT_RESTORE --> ABORT_CYCLE : Best-effort return ball to holderPose[i]
        RESTORE_TO_SPOT --> CHECK_SPOT_PRESENCE : Next Spot (i++)
    }

    PHASE_1_AUDIT --> PHASE_2_FEASIBILITY : All 4 spots audited (dispenserCount == 4)

    state PHASE_2_FEASIBILITY {
        [*] --> COUNT_INVENTORY : total[c] = 1 (dispenser) + count(holderColor == c)
        COUNT_INVENTORY --> COMPARE_NEED : need[c] = count(targetColor == c)
        COMPARE_NEED --> ABORT_CYCLE : Any total[c] < need[c] (Infeasible Target)
    }

    PHASE_2_FEASIBILITY --> PHASE_3_REPAIR : total[c] >= need[c] for all c in {Y,G,R,B}

    state PHASE_3_REPAIR {
        [*] --> EVAL_SPOT : Loop spot i = 0..3
        EVAL_SPOT --> NEXT_SPOT : holderColor[i] == targetColor[i] (Already Correct)
        EVAL_SPOT --> PULL_DISPENSER : holderColor[i] != targetColor[i] (attempt 1..20)
        PULL_DISPENSER --> SCAN_DISP_BALL : Pick dispenserPickupPose -> Place sensorPose (D = 3)
        SCAN_DISP_BALL --> PULL_DISPENSER : scanned == COLOR_NONE (Resync D = 4, retry)
        SCAN_DISP_BALL --> RECYCLE_WRONG : scanned != targetColor[i]
        RECYCLE_WRONG --> PULL_DISPENSER : Move sensorPose -> dispenserReturnPose (D = 4)
        SCAN_DISP_BALL --> SWAP_DANCE : scanned == targetColor[i] (Target rests on Sensor!)
        
        state SWAP_DANCE {
            [*] --> PICK_OLD_FROM_HOLDER : Pick wrong ball from holderPose[i]
            PICK_OLD_FROM_HOLDER --> RETURN_OLD_TO_DISP : Place into dispenserReturnPose (D: 3 -> 4)
            RETURN_OLD_TO_DISP --> MOVE_NEW_TO_HOLDER : Pick target ball from sensorPose -> holderPose[i]
        }
        SWAP_DANCE --> NEXT_SPOT : holderColor[i] = targetColor[i]
        PULL_DISPENSER --> ABORT_CYCLE : attempt > 20 (MAX_DISPENSER_ATTEMPTS exhausted)
        NEXT_SPOT --> EVAL_SPOT : i < 3
    }

    PHASE_3_REPAIR --> SERIAL_IDLE : === CYCLE COMPLETE ===
    ABORT_CYCLE --> SERIAL_IDLE : === ABORT ===
```

---

### 1B. Fixed-Station Dispenser-to-Holder Sorting FSM (`arm_v4_color_sort.ino` / `arm_v4_holder.ino` / `arm_v5_holder.ino`)

In the `v4` and `v5` fixed-station architecture, the ultrasonic sensor is eliminated in favor of deterministic station coordinates (`DISPENSER`, `COLOR_SENSOR`, `HOLDER[0..3]`, and `REJECT`) with contact switches or analog copper-mesh pads (`A0, A1, A2, A4 < 300`) confirming ball seating.

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT : Boot -> Safe 90° Midpoint -> Calibrate Colors -> Pre-check Slots

    STATE_INIT --> STATE_DONE : filledCount >= 4 at boot
    STATE_INIT --> STATE_GO_DISPENSER : filledCount < 4

    STATE_GO_DISPENSER --> STATE_GRAB_DISPENSER : Open Claw (170°) -> Lift Carry (170°,170°) -> Shoulder=20° -> Lower (45°,98°)
    STATE_GRAB_DISPENSER --> STATE_LIFT_DISPENSER : Close Claw (115°) + hold 300ms
    STATE_LIFT_DISPENSER --> STATE_GO_SENSOR : Lift Arm to Carry (Forearm=170°, Wrist=170°)
    STATE_GO_SENSOR --> STATE_RELEASE_AT_SENSOR : Rotate Shoulder=70° -> Lower (45°,98°)
    STATE_RELEASE_AT_SENSOR --> STATE_READ_COLOR : Open Claw (170°) -> Backoff (+10°/-10°) + settle 250ms

    state STATE_READ_COLOR {
        [*] --> SAMPLE_RGB : G, R, B LEDs -> A3 Photoresistor (10x5ms avg)
        SAMPLE_RGB --> CHECK_DIST : 3D Euclidean Nearest Neighbor (d <= 8000 in v4)
        CHECK_DIST --> SAMPLE_RGB : matchCount < 3 (attempt < 10)
        CHECK_DIST --> COLOR_LOCKED : 3 consecutive matches OR max attempts -> 7-seg letter
    }

    STATE_READ_COLOR --> EMPTY_STREAK_CHECK : detectedColor == 4 (No Ball)
    EMPTY_STREAK_CHECK --> STATE_GO_DISPENSER : emptyStreak < 5 (Retry Dispenser)
    EMPTY_STREAK_CHECK --> STATE_DONE : emptyStreak >= 5 (Halt: Dispenser Empty)

    STATE_READ_COLOR --> STATE_REGRAB_SENSOR : detectedColor in 0..3 (Y, G, R, B) & emptyStreak = 0
    STATE_REGRAB_SENSOR --> STATE_LIFT_SENSOR : Approach Sensor (45°,98°) -> Close Claw (115°) + 300ms

    STATE_LIFT_SENSOR --> STATE_GO_HOLDER : Lift Carry (170°,170°) & !slotFilled[detectedColor]
    STATE_LIFT_SENSOR --> STATE_GO_REJECT : Lift Carry (170°,170°) & slotFilled[detectedColor] (Duplicate!)

    STATE_GO_HOLDER --> STATE_RELEASE_HOLDER : Rotate Shoulder to {110°,130°,150°,170°}[c] -> Lower (45°,98°)
    STATE_RELEASE_HOLDER --> STATE_CONFIRM_HOLDER : Open Claw (170°) + wait 500ms
    STATE_CONFIRM_HOLDER --> STATE_LIFT_HOLDER : Poll Switch (LOW) or Copper Mesh (A0..A4 < 300)
    STATE_LIFT_HOLDER --> STATE_CHECK_DONE : Lift to Carry (170°,170°)

    STATE_GO_REJECT --> STATE_RELEASE_REJECT : Rotate Shoulder=0° -> Lower (60°,80°)
    STATE_RELEASE_REJECT --> STATE_CHECK_DONE : Open Claw (170°) + 500ms -> Lift Carry (170°,170°)

    STATE_CHECK_DONE --> STATE_GO_DISPENSER : Re-poll all 4 slots -> filledCount < 4
    STATE_CHECK_DONE --> STATE_DONE : filledCount >= 4 (All Slots Confirmed!)

    STATE_DONE --> [*] : Park at Shoulder=0°, Idle (80°,55°), Open Claw -> Halt Loop
```

---

### 1C. Ultrasonic Scan-and-Pick & Merged Color-Sort FSMs (`robotic_arm_fsm.ino` / `working_arm_code_final.ino` / `arm_v3_merged.ino`)

```mermaid
stateDiagram-v2
    [*] --> IDLE_OR_SCAN : setup()

    state "Non-Blocking Ultrasonic FSM (robotic_arm_fsm.ino)" as NB_FSM {
        IDLE --> SCAN : cmdActive (D6 HIGH for 3x20ms)
        SCAN --> IDLE : !cmdActive
        SCAN --> APPROACH : filteredCm in [8.0, 15.0] cm (Median-5 + EMA)
        APPROACH --> GRAB : Forearm reaches 105°
        GRAB --> LIFT : Wrist->60° then Hand->90° (Closed)
        LIFT --> APPROACH : handPos < 80° (Ball Slipped, retries < 2)
        LIFT --> MOVE_TO_DROP : Wrist->150°, Forearm->45°
        MOVE_TO_DROP --> RELEASE : Elbow reaches 170°
        RELEASE --> RETURN_HOME : Wrist->90° then Hand->0° (Open)
        RETURN_HOME --> SCAN : Elbow->20° & cmdActive
        RETURN_HOME --> IDLE : Elbow->20° & !cmdActive
        IDLE --> STOP_HAND : filteredCm < 8.0 cm
        SCAN --> STOP_HAND : filteredCm < 8.0 cm
        APPROACH --> STOP_HAND : filteredCm < 8.0 cm
        STOP_HAND --> IDLE : Retreat to Safe Pose & filteredCm > 15.0 cm
    }

    state "Blocking Streak-Scan + Color Bin FSM (arm_v3_merged.ino)" as V3_FSM {
        STATE_SCAN --> STATE_DETECT : Sweep 0°..135° (1° step), Hit Streak in [3..6] steps @ [3.0..14.1] cm
        STATE_SCAN --> STATE_SCAN : No valid streak -> Return to 0°
        STATE_DETECT --> STATE_PICKUP : Open Claw (170°) + 150ms
        STATE_PICKUP --> STATE_COLOR_SENSE : Lower to Pickup (UpperArm=45°, Forearm=98°)
        STATE_COLOR_SENSE --> STATE_RESET : detectedColor == 4 (Unstable / No Ball after 10 tries)
        STATE_COLOR_SENSE --> STATE_GRAB : Stable color (3 matches) in {0:Y, 1:G, 2:R, 3:B}
        STATE_GRAB --> STATE_CARRY : Close Claw (115°) + 300ms
        STATE_CARRY --> STATE_DELIVER : Lift to Carry (UpperArm=170°, Forearm=170°)
        STATE_DELIVER --> STATE_DROP : Rotate Shoulder to Bin {Y:180°, G:150°, R:120°, B:90°}
        STATE_DROP --> STATE_RESET : Open Claw (170°) + 500ms
        STATE_RESET --> STATE_SCAN : Lift Carry -> Shoulder=0° -> Scan Pose (80°,55°)
    }
```

---

## 2. Hardware Pinout & Signal Flow (`flowchart LR`)

```mermaid
flowchart LR
    subgraph Power["Power Distribution"]
        EXT_PSU["External 5-6V / >=2A DC Supply"]
        USB_PWR["5V USB / Logic Rail"]
        CAP["100 uF Decoupling Cap"]
        EXT_PSU --> CAP
    end

    subgraph Inputs["Sensors & Serial Input"]
        USB_SER["Host PC Serial Monitor\n(9600 / 115200 baud)"]
        PHOTO["Photoresistor Divider\n(Color Pad Light Sensor)"]
        HOLDERS_ANALOG["4x Holder Presence / Copper Mesh\nSpot 1 (Y): A0 | Spot 2 (G): A1\nSpot 3 (R): A2 | Spot 4 (B): A4"]
        HCSR04["HC-SR04 Ultrasonic (v1..v3)\nTRIG: D2 | ECHO: D3 or D4"]
    end

    subgraph MCU["Arduino Uno (ATmega328P)"]
        UART["Hardware UART\nRX (D0) / TX (D1)"]
        ADC["10-Bit SAR ADC\nA0, A1, A2, A3, A4"]
        FSM_CORE["Control Engine\n- 3D Euclidean Color Classifier\n- Audit / Feasibility / Repair FSM\n- Servo Trajectory Generator"]
        EEPROM_MEM["Internal EEPROM (1 KB)\nMagic 0xB011C0DE (v2)\n5x3 Color Matrix + 7 ArmPoses"]
        TIMER1["16-Bit Timer1 PWM Engine\nServo.h 50 Hz PPM"]
        GPIO_OUT["Digital GPIO Drivers"]
    end

    subgraph Illumination["RGB Color Illumination Rig"]
        LED_G["Green LED\nD8 (or D9 in v1)"]
        LED_R["Red LED\nD7 (or D5 in v3/v4)"]
        LED_B["Blue LED\nD12 (or D6/D9 in v3..v5)"]
    end

    subgraph Display["Status Display Subsystem"]
        SR_595["74HC595 Shift Register\nLATCH: D2 | DATA: D3 | CLK: D4\n(or D13 / D9 / D11 in v3/v4)"]
        SEG7["7-Segment LED Display\nShows 'y', 'g', 'r', 'b', '?'"]
    end

    subgraph Actuators["4-DOF Robotic Arm Servos"]
        SRV_ELBOW["Base / Elbow / Shoulder Servo\nD5 (Integrated) | D12 (v3/v4) | D10 (v5)"]
        SRV_FOREARM["Forearm / UpperArm Servo\nD6 (Integrated/v5) | D10 (v3/v4)"]
        SRV_WRIST["Wrist Servo\nD9 (Integrated) | D7 (v3/v4) | D5 (v5)"]
        SRV_HAND["Hand / Claw Gripper Servo\nD10 (Integrated) | D11 (testfinal/v5) | D4 (v3/v4)"]
    end

    USB_SER <-->|"Commands: t,a,v,h,p,s,r,?"| UART
    UART --> FSM_CORE
    PHOTO -->|"Analog Voltage (0..1023)\nPin A3"| ADC
    HOLDERS_ANALOG -->|"Presence >500 (Integrated)\nor Mesh <300 (v5)"| ADC
    HCSR04 -.->|"Echo Pulse (v1..v3)"| GPIO_OUT
    ADC --> FSM_CORE
    FSM_CORE <-->|"Load / Save Struct"| EEPROM_MEM
    FSM_CORE --> TIMER1
    FSM_CORE --> GPIO_OUT

    GPIO_OUT -->|"300ms Strobe"| LED_G
    GPIO_OUT -->|"300ms Strobe"| LED_R
    GPIO_OUT -->|"300ms Strobe"| LED_B
    LED_G -.->|"Reflected Flux"| PHOTO
    LED_R -.->|"Reflected Flux"| PHOTO
    LED_B -.->|"Reflected Flux"| PHOTO

    GPIO_OUT -->|"LSBFIRST Byte"| SR_595
    SR_595 -->|"Segment Lines a..g,dp"| SEG7

    TIMER1 -->|"50Hz PPM"| SRV_ELBOW
    TIMER1 -->|"50Hz PPM"| SRV_FOREARM
    TIMER1 -->|"50Hz PPM"| SRV_WRIST
    TIMER1 -->|"50Hz PPM"| SRV_HAND
    CAP --> Actuators
    USB_PWR --> MCU
```

---

## 3. End-to-End Operational Sequence (`sequenceDiagram`)

This sequence diagram traces the complete handoff in `ball_sort_integrated.ino` / `final_project_final_code.ino` from user target entry through **Audit**, **Feasibility**, and the **4-Step Dispenser-Sensor-Holder Swap Dance**.

```mermaid
sequenceDiagram
    autonumber
    actor User as User (Serial Monitor)
    participant MCU as Arduino Uno FSM
    participant EEPROM as Internal EEPROM
    participant Holders as Holder Sensors (A0,A1,A2,A4)
    participant Arm as 4-DOF Servos (D5,D6,D9,D10)
    participant RGB as RGB LEDs (D8,D7,D12) + Photo (A3)
    participant Disp as 74HC595 + 7-Seg (D2,D3,D4)

    Note over MCU,EEPROM: Boot & Initialization
    MCU->>EEPROM: EEPROM.get(0, CalibrationData)
    EEPROM-->>MCU: Magic 0xB011C0DE (v2), saved[5][3], 7x ArmPose
    MCU->>Arm: moveToPose(currentPose = {90, 90, 90, 35})

    User->>MCU: Send 's' + "BRYG\n" (Set Target Sequence)
    MCU-->>User: Target set: Spot 1=Blue, Spot 2=Red, Spot 3=Yellow, Spot 4=Green

    User->>MCU: Send 'r' (Run Full Cycle)

    rect rgb(30, 45, 70)
        Note over MCU,Disp: PHASE 1: AUDIT (Spots i = 0..3, Dispenser Inventory D = 4)
        loop For each Spot i = 0 to 3
            MCU->>Holders: analogRead(holderPins[i])
            Holders-->>MCU: ADC > 500 (Occupied)
            MCU->>Arm: openHand(35°) -> moveToPose(holderPose[i]) -> closeHand(85°)
            MCU->>Arm: moveToPose(sensorPose) -> openHand(35°) + delay(500ms)
            loop Until 3 consecutive identical matches (REQUIRED_STABLE = 3)
                MCU->>RGB: Strobe G(300ms), R(300ms), B(300ms) + 10x5ms ADC avg
                RGB-->>MCU: Reading now[3] = [G_adc, R_adc, B_adc]
                MCU->>MCU: bestMatch(now) via argmin ||now - saved[c]||²
            end
            MCU->>Disp: shiftOut(LSBFIRST, pattern[scanned])
            MCU->>MCU: Record holderColor[i] = scanned
            MCU->>Arm: pickBallFromPose(sensorPose) -> placeBallAtPose(holderPose[i])
        end
    end

    rect rgb(25, 60, 45)
        Note over MCU: PHASE 2: FEASIBILITY CHECK
        MCU->>MCU: total[c] = 1 (dispenser) + count(holderColor == c)
        MCU->>MCU: need[c] = count(targetColor == c)
        MCU-->>User: Verify total[c] >= need[c] for Yellow, Green, Red, Blue (OK)
    end

    rect rgb(65, 35, 35)
        Note over MCU,Disp: PHASE 3: REPAIR & IN-PLACE SWAP DANCE
        loop For each Spot i = 0 to 3 where holderColor[i] != targetColor[i]
            loop Dispenser Search (attempt = 1..20)
                MCU->>Arm: pickBallFromPose(dispenserPickupPose) (D: 4 -> 3)
                MCU->>Arm: placeBallAtPose(sensorPose) + delay(500ms)
                MCU->>RGB: scanStableColor() (3 consecutive matches)
                RGB-->>MCU: scanned color index
                MCU->>Disp: showColorLetter(scanned)
                alt scanned != targetColor[i] (Wrong Color Ball)
                    MCU->>Arm: pickBallFromPose(sensorPose) -> placeBallAtPose(dispenserReturnPose) (D: 3 -> 4)
                else scanned == targetColor[i] (Target Ball Found! Swap Dance Begins)
                    Note over Arm,RGB: Step 1: Target ball stays parked on Color Sensor Pad (D = 3)
                    MCU->>Arm: Step 2: pickBallFromPose(holderPose[i]) (Grab wrong ball from Spot i)
                    MCU->>Arm: Step 3: placeBallAtPose(dispenserReturnPose) (Return wrong ball, D: 3 -> 4)
                    MCU->>Arm: Step 4: pickBallFromPose(sensorPose) -> placeBallAtPose(holderPose[i])
                    MCU->>MCU: Update holderColor[i] = targetColor[i]
                end
            end
        end
    end

    MCU-->>User: === CYCLE COMPLETE ===
```

---

## 4. Sketch Version Evolution & Architecture Comparison

| Version / Sketch | Architecture & Control Paradigm | Ball Detection & Presence | Color Sensing Method | Servo Pins (`Base/Shoulder/Elbow`, `Forearm/Upper`, `Wrist`, `Hand/Claw`) | RGB LED & Photoresistor Pins | 74HC595 Display Pins (`LATCH`, `DATA`, `CLK`) | Key Innovations & Trade-offs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`final_project_start.ino`** | Simple 3-state cyclic timer (`delay(1000)`) | None | None (LED strobe test only) | None | `R=D2`, `B=D3`, `G=D4`, `Common=A0` | None | Verified common-cathode RGB LED wiring and serial logging. |
| **`final_project_incomplete.ino`** | Blocking procedural loop with `goto ColorCheck` | Manual ball load | Raw heuristic comparisons (`g>r`, `abs(r-g)<=50` for yellow) | None | `R=D2`, `B=D3`, `G=D4` (`analogWrite`), `Sense=A0` | `LATCH=D8`, `DATA=D9`, `CLK=D11` (`MSBFIRST`) | First 7-segment integration; suffered from ambient light drift. |
| **`final_project_v1.ino`** | Blocking loop (`settle=500ms`, `between=600ms`) | None | 10-sample average + relative margin (`strongGap=50`, `yellowClose=120`) | None | `R=D2`, `B=D3`, `G=D4`, `Common=A0`, `Sensor=A1` | None | Added 10-sample noise averaging and margin heuristics. |
| **`working_photo_resistor_code.cpp`** | Interactive Serial (`t`/`p`) + continuous scan | `No Ball` calibrated class (index 4) | **3D Squared Euclidean Distance** (`dist = dx²+dy²+dz²`), `REQUIRED_STABLE=3` | None | `G=D8`, `R=D7`, `B=D12`, `Photo=A3` (`300ms` on / `100ms` off) | `LATCH=D2`, `DATA=D3`, `CLK=D4` (`LSBFIRST`) | Replaced brittle thresholds with k-NN (`k=1`) calibrated RGB centroids; resolved pin conflict in `final_project_color_detection_code.ino`. |
| **`robotic_arm_fsm.ino`** (`v1/robotic_arm_fsm`) | **Non-blocking `millis()`** 9-state FSM (`STEP_MS=15ms`) | `HC-SR04` (`TRIG=D2, ECHO=D4`), Median-5 + EMA filter (`[8..15] cm`), `LED_CMD=D6` | External sequencer digital trigger (`D6`) | `Elbow=D5`, `Forearm=D11`, `Wrist=D3`, `Hand=D7` | None | `LATCH=D8`, `DATA=D12`, `CLK=D13` + 4x Digit Commons `A0..A3` (`3ms` mux) | Real-time non-blocking multiplex + safety `STOP_HAND` (`<8cm`) + slip retry in `LIFT`. |
| **`final_project_sorting_fsm.ino`** (`v1`) | **Non-blocking `millis()`** 9-state color-sorting FSM | `HC-SR04` safety stop (`<8cm`) + single Holder contact (`A1 >= 700`) | Hybrid: Calibrated 3D Euclidean if calibrated, else Heuristic fallback | `Elbow=D5`, `Forearm=D11`, `Wrist=D3`, `Hand=D7` | `R=D6`, `G=D9`, `B=D10`, `Photo=A0` | `LATCH=D8`, `DATA=D12`, `CLK=D13` (`MSBFIRST`) | Non-blocking color channel state machine + 4 color drop bins (`115°, 135°, 155°, 175°`). |
| **`robotic_fsm_working.ino`** & **`working_arm_code_final.ino`** | Blocking 8-state ultrasonic scan-and-pick FSM | `HC-SR04` (`TRIG=D2, ECHO=D3`) angular streak filter (`3..6` steps @ `3.0..14.1 cm`) | None (single drop angle `180°`) | `Shoulder=D12`, `Upper/Forearm=D10`, `Forearm/Wrist=D7`, `Wrist/Hand=D4` | None | None | Streak width rejection filters out narrow noise (<3°) and wide walls (>6°). |
| **`arm_v3_merged.ino`** | Blocking 9-state merged ultrasonic + color sort FSM | `HC-SR04` (`TRIG=D2, ECHO=D3`) streak filter (`3..6` steps) | 3D Squared Euclidean (`MAX_COLOR_ATTEMPTS=10`, `REQUIRED_STABLE=3`) | `Shoulder=D12`, `UpperArm=D10`, `Forearm=D7`, `Wrist(Claw)=D4` | `R=D5`, `G=D8`, `B=D6`, `Photo=A3` | `LATCH=D13`, `DATA=D9`, `CLK=D11` (`LSBFIRST`) | Unified `working_arm_code_final` + `working_photo_resistor_code`; de-conflicted all pins; added per-color `DROP_SHOULDER={180,150,120,90}`. |
| **`arm_v4_color_sort.ino`** | Blocking 12-state fixed-station FSM + `teachMode()` | 4x Digital Holder Switches `HOLDER_SW={D2,D3,A0,A1}` (`INPUT_PULLUP`, `LOW`=seated) | 3D Squared Euclidean + `NO_BALL_DIST_THRESHOLD=8000L` | `Elbow=D12`, `Forearm=D10`, `Wrist=D7`, `Hand=D4` | `R=D5`, `G=D8`, `B=D6`, `Photo=A3` | `LATCH=D13`, `DATA=D9`, `CLK=D11` | Eliminated ultrasonic scanning; introduced Dispenser → Sensor Pad → Holder transfer & interactive serial jog/teach mode. |
| **`arm_v4_holder.ino`** | Blocking 17-state fixed-station FSM with Reject bin | 4x Debounced Holder Switches `SLOT_PIN={D2,D3,A0,A1}` (3/5 reads `LOW`) | 3D Squared Euclidean (`REQUIRED_STABLE=3`, `MAX_COLOR_ATTEMPTS=10`) | `Shoulder=D12`, `UpperArm=D10`, `Forearm=D7`, `Wrist(Claw)=D4` | `R=D5`, `G=D8`, `B=D6`, `Photo=A3` | `LATCH=D13`, `DATA=D9`, `CLK=D11` | Added explicit `REJECT` station (`0°,60°,80°`) for duplicate colors and claw backoff (`+10°/-10°`) during color sensing. |
| **`arm_v5_arm_only.ino`** | Blocking 15-state fixed-station FSM (software slot tracking) | Software array `slotFilled[4]` (no physical slot sensors) | 3D Squared Euclidean (`PIN_PHOTO=A3`) | `Shoulder=D10`, `Forearm=D6`, `Wrist=D5`, `Hand=D1 (TX!)` | `R=D7`, `G=D8`, `B=D9`, `Photo=A3` | `LATCH=D2`, `DATA=D3`, `CLK=D4` | Simplified wiring without mesh switches; revealed `D1 (UART TX)` servo timer conflict. |
| **`arm_v5_holder.ino`** | Blocking 17-state fixed-station FSM with Copper Mesh | 4x Analog Copper Mesh Pads `MESH_PIN={A0,A1,A2,A4}` (`< 300` = seated) | 3D Squared Euclidean (`PIN_PHOTO=A3`) | `Shoulder=D10`, `Forearm=D6`, `Wrist=D5`, `Hand=D11` | `R=D7`, `G=D8`, `B=D9`, `Photo=A3` | `LATCH=D2`, `DATA=D3`, `CLK=D4` | Fixed `D1` TX bug by moving Hand to `D11`; added analog copper-mesh verification (`MESH_THRESHOLD=300`) and safe `90°` startup. |
| **`testfinal_code1.ino`** | Interactive Serial + Automated **Audit/Repair** (`EEPROM_MAGIC=0xB011C0E2`) | 4x Analog Holder Sensors `A0,A1,A2,A4 > 500` | 3D Squared Euclidean (`G=D8, R=D7, B=D12, S=A3`) | `Elbow=D5`, `Forearm=D6`, `Wrist=D9`, `Hand=D11` | `G=D8`, `R=D7`, `B=D12`, `Photo=A3` | `LATCH=D2`, `DATA=D3`, `CLK=D4` | Added EEPROM persistence, ramped motion (`2° / 22ms`), safe joint clamping, and full holder audit + dispenser search. |
| **`ball_sort_integrated.ino`** & **`final_project_final_code.ino`** | **Complete 3-Phase Audit + Feasibility + Swap-Repair** (`EEPROM_MAGIC=0xB011C0DE` v2) | 4x Analog Holder Presence Sensors `A0,A1,A2,A4 > 500` + `dispenserCount` invariant (`D=4`) | 3D Squared Euclidean (`G=D8, R=D7, B=D12, S=A3`, `REQUIRED_STABLE=3`) | `Elbow=D5`, `Forearm=D6`, `Wrist=D9`, `Hand=D10` (`Open=35°, Closed=85°`) | `G=D8`, `R=D7`, `B=D12`, `Photo=A3` | `LATCH=D2`, `DATA=D3`, `CLK=D4` | Added arbitrary user target sequences (`s` -> e.g. `BRYG`), inventory feasibility check, and 4-step in-place sensor/dispenser swap dance. |

---

## 5. Exact Servo Waypoints & Pose Tables Across Sketches

### 5A. Fixed-Station Waypoints (`arm_v4_color_sort.ino`, `arm_v4_holder.ino`, `arm_v5_arm_only.ino`, `arm_v5_holder.ino`)

| Station / Pose | Base (`Shoulder` / `Elbow`) | Lift (`Forearm` / `UpperArm`) | Reach (`Wrist` / `Forearm`) | Gripper (`Hand` / `Claw`) | Dwell / Timing Constants |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Startup Safe Midpoint** (`v5_holder`) | `90°` | `90°` | `90°` | `170°` (Open) | `1000 ms` boot settle |
| **Home / Idle Park** (`v4_holder` / `v5`) | `0°` | `80°` | `55°` | `170°` (Open) | `POSE_SETTLE_MS = 150 ms` |
| **Carry / Transit Lift** (`v3`..`v5`) | *Maintained* | `170°` | `170°` | `115°` (Closed) or `170°` (Open) | `SERVO_SPEED_MS = 15 ms/deg` |
| **Dispenser Pickup** (`v4_holder` / `v5`) | `20°` (`30°` in `v4_color_sort`) | `45°` | `98°` | `170° → 115°` (Close) | `GRIP_HOLD_MS = 300 ms` |
| **Color Sensor Place** (`v4_holder` / `v5`) | `70°` | `45°` (`50°` in `v4_color_sort`) | `98°` (`95°` in `v4_color_sort`) | `115° → 170°` (Open) | Releases ball onto sensor pad |
| **Color Sensor Read Backoff** (`v4_holder` / `v5`) | `70°` | `55°` (`45° + 10°` delta) | `88°` (`98° - 10°` delta) | `170°` (Open) | `SENSE_SETTLE_MS = 250 ms` + `~1.35 s/scan` |
| **Color Sensor Re-Grab** (`v4_holder` / `v5`) | `70°` | `45°` | `98°` | `170° → 115°` (Close) | `GRIP_HOLD_MS = 300 ms` |
| **Holder Slot 0 — Yellow** | `110°` | `45°` (`55°` in `v4_color_sort`) | `98°` (`95°` in `v4_color_sort`) | `115° → 170°` (Open) | `DROP_HOLD_MS = 500 ms` |
| **Holder Slot 1 — Green** | `130°` | `45°` (`55°` in `v4_color_sort`) | `98°` (`95°` in `v4_color_sort`) | `115° → 170°` (Open) | `DROP_HOLD_MS = 500 ms` |
| **Holder Slot 2 — Red** | `150°` | `45°` (`55°` in `v4_color_sort`) | `98°` (`95°` in `v4_color_sort`) | `115° → 170°` (Open) | `DROP_HOLD_MS = 500 ms` |
| **Holder Slot 3 — Blue** | `170°` (`175°` in `v4_color_sort`) | `45°` (`55°` in `v4_color_sort`) | `98°` (`95°` in `v4_color_sort`) | `115° → 170°` (Open) | `DROP_HOLD_MS = 500 ms` |
| **Reject Bin** (`v4_holder` / `v5`) | `0°` | `60°` | `80°` | `115° → 170°` (Open) | `DROP_HOLD_MS = 500 ms` |

### 5B. EEPROM-Calibrated Stations (`ball_sort_integrated.ino` / `final_project_final_code.ino` vs `testfinal_code1.ino`)

| Parameter / Station | `ball_sort_integrated.ino` / `final_project_final_code.ino` | `testfinal_code1.ino` |
| :--- | :--- | :--- |
| **Servo Pins (`ELBOW`, `FOREARM`, `WRIST`, `HAND`)** | `D5`, `D6`, `D9`, `D10` | `D5`, `D6`, `D9`, `D11` |
| **Hand Open / Closed Angles** | `HAND_OPEN = 35°`, `HAND_CLOSED = 85°` | `HAND_OPEN = 120°`, `HAND_CLOSED = 35°` (Clamped `20°..140°`) |
| **Joint Safe Limits** | `0°..180°` all joints | `Elbow: 0..180°`, `Forearm: 20..160°`, `Wrist: 0..180°`, `Hand: 20..140°` |
| **Joint Trajectory Execution** | Sequential write (`elbow -> forearm -> wrist -> hand`) with `250 ms` inter-joint delay; `500 ms` hand open/close | Ramped `rampServoAngle()` (`2°` step every `22 ms` = `90.9°/s`) + `120 ms` inter-joint settle; `300 ms` pick/place delay |
| **Calibrated EEPROM Struct** | `dispenserPickupPose`, `sensorPose`, `dispenserReturnPose`, `holderPose[0..3]` (`EEPROM_MAGIC = 0xB011C0DE`, `v2`) | `dispenserPickupPose`, `sensorPose`, `dispenserReturnPose`, `holderPose[0..3]` (`EEPROM_MAGIC = 0xB011C0E2`) |
