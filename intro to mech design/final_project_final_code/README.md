# Final Project Production Code (`final_project_final_code.ino`) — Architecture & Diagrams

> **Live Interactive Simulator**: [Open Ball-Sorting FSM, Turret & 3D RGB Classifier Simulator (`ball-sort-fsm.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

This folder contains the culminating production release (`final_project_final_code.ino`) of the **Mechatronic Ball-Sorting Robotic Arm**, featuring EEPROM-persisted 7-station pose & 5-class RGB calibration (`EEPROM_MAGIC = 0xB011C0DE`), analog holder presence verification (`A0, A1, A2, A4 > 500`), and the 3-Phase **Audit → Feasibility → 4-Step In-Place Swap-Repair** finite state machine.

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
        USB_SER["Host PC Serial Monitor\n(9600 baud)"]
        PHOTO["Photoresistor Divider\n(Color Pad Light Sensor)"]
        HOLDERS_ANALOG["4x Holder Presence Sensors\nSpot 1 (Y): A0 | Spot 2 (G): A1\nSpot 3 (R): A2 | Spot 4 (B): A4"]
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
        LED_G["Green LED (D8)"]
        LED_R["Red LED (D7)"]
        LED_B["Blue LED (D12)"]
    end

    subgraph Display["Status Display Subsystem"]
        SR_595["74HC595 Shift Register\nLATCH: D2 | DATA: D3 | CLK: D4"]
        SEG7["7-Segment LED Display\nShows 'y', 'g', 'r', 'b', '?'"]
    end

    subgraph Actuators["4-DOF Robotic Arm Servos"]
        SRV_ELBOW["Elbow / Base Servo (D5)"]
        SRV_FOREARM["Forearm Servo (D6)"]
        SRV_WRIST["Wrist Servo (D9)"]
        SRV_HAND["Hand / Claw Servo (D10)"]
    end

    USB_SER <-->|"Commands: t,a,v,h,p,s,r,?"| UART
    UART --> FSM_CORE
    PHOTO -->|"Analog Voltage (0..1023)\nPin A3"| ADC
    HOLDERS_ANALOG -->|"Presence >500"| ADC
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
