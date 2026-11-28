# Arm Handoff Final Project — End-to-End Full-Stack System Architecture, FSM & Diagnostics

> **Live Interactive Workbench**: [Open Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/) | [Ball-Sort & RGB Classifier Simulator (`ball-sort-fsm.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html)
> **Primary Firmware**: `firmware/arm-handoff-controller.ino` (`8,820 B` Flash / `27%`, `911 B` SRAM / `44%` on ATmega328P)
> **Specifications**: `backend/api-contract.md`, `web/dashboard-requirements.md`, `docs/final-project-execution-plan.md`, `docs/upload-diagnosis-and-problems.md`

This project provides the complete implementation path and visual architecture from embedded Arduino Uno firmware (`arm-handoff-controller.ino`) to a Python serial bridge, FastAPI backend, and real-time React/Next.js telemetry dashboard.

---

## High-Resolution Architecture Diagrams (`180 DPI`)

### 1. Arm Handoff System — 5-Layer Full-Stack Telemetry Architecture & 9-State Deterministic FSM
![Arm Handoff Full-Stack Architecture](../../../visuals/architecture/arm_handoff_fullstack_architecture.png)

### 2. Master Repository Architecture & ATmega328P Pin Allocation Matrix
![Master Repository Architecture and Pin Matrix](../../../visuals/architecture/repo_master_architecture_and_pin_matrix.png)

---

## 1. Project Goal & Folder Guide

Build an autonomous robotic handoff system that:
- Detects object presence & range with an `HC-SR04` ultrasonic sensor (`3.0–14.1 cm`, 3–6 step streak filter),
- Classifies object color robustly via sequential RGB illumination (`D5, D8, D6`) + photoresistor (`A3`) using 3D squared Euclidean nearest-neighbor matching (`REQUIRED_STABLE = 3`),
- Displays the classified symbol (`y, g, r, b, ?`) on a `74HC595`-driven 7-segment display (`D9, D11, D13`),
- Streams structured telemetry over `115200 baud` UART to a Python serial bridge and FastAPI + SQLite/PostgreSQL backend,
- Renders live class counts, event logs, and latency metrics ($\le 2.0\text{ s}$ SLA) on a React/Next.js dashboard.

- **`firmware/`** → Arduino control code (`arm-handoff-controller.ino`).
- **`backend/`** → REST API contracts (`POST /api/v1/events`, `GET /api/v1/events/recent`, `GET /api/v1/health`).
- **`web/`** → Frontend dashboard requirements and UI flow.
- **`docs/`** → Execution plan, timeline, and STK500 upload fault diagnostics.

---

## 2. End-to-End Full-Stack System Architecture (`flowchart TB`)

```mermaid
flowchart TB
  subgraph HW["1. Physical Layer — Peripherals & Actuators"]
    direction TB
    SERVOS["4x Servos (5V External Rail)\n• Hand (Gripper): D4 [Open 170° / Closed 115°]\n• Wrist Pitch: D7\n• Forearm Pitch: D10\n• Elbow Base Yaw: D12 [Scan 0°..135° / Drop 90°..180°]"]
    SONAR["HC-SR04 Ultrasonic Sensor\n• TRIG: D2 | ECHO: D3\n• Range Gate: 3.0–14.1 cm\n• Spread Filter: <= 0.5 cm (2 samples)"]
    OPTICAL["RGB LED + Photoresistor Color Sensor\n• LED_R: D5 | LED_G: D8 | LED_B: D6\n• Photoresistor ADC: A3 (10x 5ms avg)\n• Illumination: 300ms ON / 100ms OFF"]
    DISPLAY["74HC595 Shift Register + 7-Segment\n• DATA: D9 | CLK: D11 | LATCH: D13\n• LSBFIRST Glyphs: y, g, r, b, ?"]
  end

  subgraph MCU["2. Embedded Firmware Layer — Arduino Uno (ATmega328P @ 16 MHz)"]
    direction TB
    CAL["Serial Command & Calibration Engine\n• 115200 baud UART (D0 RX / D1 TX Reserved)\n• 't'/'T': 5-Class RGB Baseline Capture (saved[5][3])\n• 'p'/'P': Dump Calibration Matrix"]
    FSM["9-State Deterministic Control FSM\n• STATE_SCAN -> STATE_DETECT -> STATE_PICKUP\n• STATE_COLOR_SENSE (3x consecutive 3D Euclidean NN)\n• STATE_GRAB -> STATE_CARRY -> STATE_DELIVER -> STATE_DROP -> STATE_RESET"]
  end

  subgraph BRIDGE["3. Edge Transport Layer — Python Serial Bridge Service"]
    direction TB
    PY_SER["PySerial Listener (COM3 @ 115200 8N1)\n• Auto-reconnect & port-lock avoidance\n• Regex parser for 'G=<g>, R=<r>, B=<b>'\n  and 'classified=<token>'"]
    CONF["Event Normalizer & Confidence Estimator\n• Attaches ISO-8601 UTC timestamp\n• Computes NN distance confidence score\n• Tags device_id = 'arm-handoff-01'"]
  end

  subgraph BACKEND["4. Backend API & Persistence Layer — FastAPI + SQLite / PostgreSQL"]
    direction TB
    POST_EVT["POST /api/v1/events\n• Validates sensor RGB + classification payload\n• Generates event_id (e.g., 'evt_123')"]
    GET_REC["GET /api/v1/events/recent?limit=25\n• Streams latest N classification records\n• Sub-2s end-to-end latency SLA"]
    GET_HLT["GET /api/v1/health\n• Service & bridge liveness probe"]
    DB[("SQLite / PostgreSQL\nEvents Store\n(timestamp, r, g, b, class, conf, device_id)")]
  end

  subgraph WEB["5. Presentation Layer — React / Next.js Telemetry Dashboard"]
    direction TB
    CARD["Live Status Card\n• Last classified color (Text + Accessible Icon)\n• Last event timestamp & connection state"]
    TABLE["Event Stream Table\n• Real-time log: Timestamp, RGB(r,g,b),\n  Classification, Confidence"]
    CHART["Aggregate Class Frequency Chart\n• Bar chart of Yellow / Green / Red / Blue / No Ball\n  counts over time window"]
    LAT["Latency & Reliability Panel\n• Moving average of sensor-to-UI delay (<= 2.0s SLA)\n• 'No data' offline fallback banner"]
  end

  SONAR -->|"pulseIn(ECHO, HIGH, 30000us)"| FSM
  OPTICAL -->|"analogRead(A3) [0..1023]"| FSM
  FSM -->|"Servo.write() @ 15ms/deg"| SERVOS
  FSM -->|"shiftOut(D9, D11, LSBFIRST)"| DISPLAY
  CAL <-->|"calibrated flag & saved[5][3]"| FSM

  FSM -->|"USB CDC UART (COM3 @ 115200)\nG=..., R=..., B=...\nclassified=red"| PY_SER
  PY_SER --> CONF
  CONF -->|"HTTP POST JSON"| POST_EVT
  POST_EVT -->|"INSERT event"| DB
  DB -->|"SELECT recent(25)"| GET_REC
  GET_REC -->|"1s Polling / WebSocket JSON"| CARD
  GET_REC --> TABLE
  GET_REC --> CHART
  GET_HLT --> LAT
```

### Hardware Pin Allocation & Kinematic Pose Reference (`arm-handoff-controller.ino`)

| Subsystem | Signal / Constant | Arduino Pin | Direction / Mode | Firmware Parameters & Timing |
| :--- | :--- | :---: | :---: | :--- |
| **USB UART** | `RX` / `TX` | `D0`, `D1` | Hardware UART | `115200 baud` — **Strictly reserved** (no external wiring during upload/run) |
| **Ultrasonic** | `TRIG_PIN` | `D2` | `OUTPUT` | `4 µs` LOW $\rightarrow$ `10 µs` HIGH trigger pulse |
| **Ultrasonic** | `ECHO_PIN` | `D3` | `INPUT` | `pulseIn(D3, HIGH, 30000)` $\rightarrow$ `dist = (dur * 0.0343) / 2.0` |
| **Servos** | `HAND_PIN` | `D4` | `OUTPUT` (Servo) | `HAND_OPEN = 170°`, `HAND_CLOSED = 115°`, `GRIP_HOLD_MS = 300 ms` |
| **RGB Sensor** | `PIN_LED_R` | `D5` | `OUTPUT` | Red illumination channel (`300 ms` settle, `100 ms` cool-down) |
| **RGB Sensor** | `PIN_LED_B` | `D6` | `OUTPUT` | Blue illumination channel (`300 ms` settle, `100 ms` cool-down) |
| **Servos** | `WRIST_PIN` | `D7` | `OUTPUT` (Servo) | Scan: `55°` $\rightarrow$ Pickup: `98°` $\rightarrow$ Carry: `170°` $\rightarrow$ Drop: `170°` |
| **RGB Sensor** | `PIN_LED_G` | `D8` | `OUTPUT` | Green illumination channel (`300 ms` settle, `100 ms` cool-down) |
| **74HC595** | `SR_DATA` | `D9` | `OUTPUT` | Serial data input (`DS`) for 7-segment display (`LSBFIRST`) |
| **Servos** | `FOREARM_PIN` | `D10` | `OUTPUT` (Servo) | Scan: `80°` $\rightarrow$ Pickup: `45°` $\rightarrow$ Carry: `170°` $\rightarrow$ Drop: `170°` |
| **74HC595** | `SR_CLK` | `D11` | `OUTPUT` | Shift register clock (`SRCLK`) |
| **Servos** | `ELBOW_PIN` | `D12` | `OUTPUT` (Servo) | Scan: `0°..135°` (`1°` step) $\rightarrow$ Drop: `Y:180°, G:150°, R:120°, B:90°, None:180°` |
| **74HC595** | `SR_LATCH` | `D13` | `OUTPUT` | Storage register latch (`RCLK`) |
| **Photoresistor**| `PIN_PHOTO` | `A3` | `INPUT` (ADC) | 10-sample average (`5 ms` interval) per LED channel $\rightarrow$ `reading[3] = {G, R, B}` |

---

## 3. Serial Protocol & REST API Sequence Diagram (`sequenceDiagram`)

```mermaid
sequenceDiagram
  autonumber
  actor Op as Operator
  participant MCU as Arduino Uno<br/>(arm-handoff-controller.ino)
  participant Bridge as Python Serial Bridge<br/>(COM3 @ 115200)
  participant API as FastAPI Backend<br/>(/api/v1/*)
  participant DB as SQLite / PostgreSQL
  participant UI as React / Next.js<br/>Telemetry Dashboard

  Note over Op,MCU: Phase 1 — Startup & Interactive 5-Class Calibration
  MCU->>Bridge: "Robot started.\nManual calibration required...\nType t to calibrate."
  Op->>MCU: Send 't' + Enter over Serial
  MCU->>Op: "CALIBRATION START"
  loop For i = 0..4 (Yellow, Green, Red, Blue, No Ball)
    MCU->>Op: "Place <COLOR_NAMES[i]> ball/state\nPress Enter"
    Op->>MCU: Press Enter
    Note over MCU: getColor(temp):<br/>G(D8) -> R(D5) -> B(D6)<br/>300ms ON + 10x5ms ADC(A3) + 100ms OFF
    MCU->>Op: "<COLOR_NAMES[i]> saved"
  end
  MCU->>Op: "CALIBRATION DONE" + printColors()<br/>"Press Enter to begin autonomous scanning..."
  Op->>MCU: Press Enter
  Note over MCU: calibrated = true<br/>currentState = STATE_SCAN

  Note over MCU,UI: Phase 2 — Autonomous Scan, Optical Classification & Telemetry Pipeline
  loop Autonomous Handoff Cycle (STATE_SCAN -> STATE_RESET)
    Note over MCU: STATE_SCAN: Sweep Elbow 0°..135° (1° step, 10ms settle)<br/>getStableDistance(): 2 samples, spread <= 0.5 cm<br/>Range [3.0, 14.1] cm, Streak 3..6 steps
    MCU-->>Bridge: "Candidate dist: <d> cm"
    MCU-->>Bridge: "Ball accepted at angle <bestElbowAngle> dist <bestDist>"
    Note over MCU: STATE_DETECT: Hand Open (170°)<br/>STATE_PICKUP: Forearm -> 45°, Wrist -> 98°
    Note over MCU: STATE_COLOR_SENSE: Up to 10 attempts<br/>Requires REQUIRED_STABLE = 3 identical NN matches<br/>bestMatch() minimizes (G-g0)² + (R-r0)² + (B-b0)²
    alt 3 Consecutive Stable Matches Achieved
      Note over MCU: showColorLetter(detectedColor) via 74HC595
      MCU->>Bridge: "G=<g>, R=<r>, B=<b>\nclassified=<yellow|green|red|blue|no_ball>"
      Note over Bridge: Parse RGB tuple & token<br/>Compute confidence & UTC timestamp
      Bridge->>API: POST /api/v1/events<br/>{"timestamp": "2026-04-26T18:20:00Z", "sensor": {"r":512,"g":478,"b":301},<br/>"classification": "red", "confidence": 0.91, "device_id": "arm-handoff-01"}
      API->>DB: INSERT INTO events (...)
      DB-->>API: Row committed (event_id = "evt_123")
      API-->>Bridge: 200 OK {"ok": true, "event_id": "evt_123"}
      Note over MCU: STATE_GRAB: Hand -> 115° (hold 300ms)<br/>STATE_CARRY: Forearm -> 170°, Wrist -> 170°<br/>STATE_DELIVER: Elbow -> DROP_ELBOW[color], Pose(170°,170°)<br/>STATE_DROP: Hand -> 170° (hold 500ms)<br/>STATE_RESET: Return to Scan Pose (80°,55°), Elbow -> 0°
    else Failed to Stabilize After 10 Attempts
      MCU->>Bridge: "Color sense failed after 10 attempts. Resetting..."
      Note over MCU: clearDisplay(), transition -> STATE_RESET
    end
  end

  Note over API,UI: Phase 3 — Dashboard Telemetry Sync (<= 2.0s End-to-End SLA)
  loop Every 1s Polling (or WebSocket Push)
    UI->>API: GET /api/v1/events/recent?limit=25
    API->>DB: SELECT * FROM events ORDER BY timestamp DESC LIMIT 25
    DB-->>API: Recent event rows
    API-->>UI: 200 OK {"events": [...]}
    UI->>API: GET /api/v1/health
    API-->>UI: 200 OK (Device & API Healthy)
    Note over UI: Update Live Status Card, Event Stream Table,<br/>Class Frequency Bar Chart & Latency Moving Avg
  end
```

---

## 4. Firmware Finite State Machine (`arm-handoff-controller.ino`)

```mermaid
stateDiagram-v2
  direction TB

  [*] --> UNCALIBRATED : setup()\nAttach Servos (D4,D7,D10,D12)\nInit Pose: Elbow=0°, Forearm=80°, Wrist=55°, Hand=170°

  state "UNCALIBRATED (Pre-Scan Gate)" as UNCALIBRATED {
    [*] --> WaitSerialCmd
    WaitSerialCmd --> RunCalibrate : Serial 't' or 'T'
    WaitSerialCmd --> PrintSaved : Serial 'p' or 'P'\nprintColors()
    PrintSaved --> WaitSerialCmd
    RunCalibrate : calibrate()\nCapture RGB for Yellow, Green, Red, Blue, No Ball\nsaved[5][3] populated, clearDisplay()\ncalibrated = true
  }

  UNCALIBRATED --> STATE_SCAN : Enter pressed after calibration\n(calibrated == true)

  state "STATE_SCAN (Ultrasonic Sweep)" as STATE_SCAN {
    [*] --> SweepLoop
    SweepLoop : Sweep Elbow angle = 0° to 135° (step 1°, delay 10ms)\nRead HC-SR04 (D2/D3): 2 samples, spread <= 0.5 cm\nHit if dist in [3.0, 14.1] cm & >= 2.5 cm\nTrack consecutive hit streak & min distance angle
  }

  STATE_SCAN --> STATE_SCAN : No valid streak in [3, 6] steps\nmoveServoSmooth(elbow, 0°), delay(150ms)
  STATE_SCAN --> STATE_DETECT : foundBall == true (3 <= streak <= 6)\nmoveServoSmooth(elbow, bestElbowAngle)

  state "STATE_DETECT (Pre-Pickup Hand Prep)" as STATE_DETECT {
    [*] --> EnsureOpen
    EnsureOpen : moveServoSmooth(hand, 170°)\ndelay(POSE_SETTLE_MS = 150ms)
  }

  STATE_DETECT --> STATE_PICKUP : Hand verified open

  state "STATE_PICKUP (Approach Ball)" as STATE_PICKUP {
    [*] --> LowerArm
    LowerArm : moveToPose(PICKUP_FOREARM=45°, PICKUP_WRIST=98°)\nSimultaneous 1° step @ 15ms/deg + 150ms settle
  }

  STATE_PICKUP --> STATE_COLOR_SENSE : Arm positioned over ball

  state "STATE_COLOR_SENSE (RGB Optical Classifier)" as STATE_COLOR_SENSE {
    [*] --> SenseLoop
    SenseLoop : Up to COLOR_SENSE_ATTEMPTS = 10 (50ms retry)\ngetColor(reading): G(D8), R(D5), B(D6) @ 300ms ON / 100ms OFF\nbestMatch(): 3D Euclidean squared distance to saved[0..4]\nIncrement matchCount if match == lastMatch
  }

  STATE_COLOR_SENSE --> STATE_GRAB : matchCount >= REQUIRED_STABLE (3)\nshowColorLetter(detectedColor) on 74HC595\nEmit Serial: "G=.., R=.., B=.."\nEmit Serial: "classified=<token>"
  STATE_COLOR_SENSE --> STATE_RESET : attempts == 10 (Unstable reading)\nclearDisplay(), detectedColor = NO_BALL_INDEX (4)

  state "STATE_GRAB (Actuate Gripper)" as STATE_GRAB {
    [*] --> CloseGripper
    CloseGripper : moveServoSmooth(hand, HAND_CLOSED = 115°)\ndelay(GRIP_HOLD_MS = 300ms)
  }

  STATE_GRAB --> STATE_CARRY : Ball secured in gripper

  state "STATE_CARRY (Lift to Safe Transit Height)" as STATE_CARRY {
    [*] --> LiftArm
    LiftArm : moveToPose(CARRY_FOREARM=170°, CARRY_WRIST=170°)\n150ms pose settle
  }

  STATE_CARRY --> STATE_DELIVER : Transit altitude reached

  state "STATE_DELIVER (Rotate to Color-Specific Drop Zone)" as STATE_DELIVER {
    [*] --> SwingToZone
    SwingToZone : Select DROP_ELBOW[detectedColor]:\n• Yellow (0) -> 180°\n• Green (1) -> 150°\n• Red (2) -> 120°\n• Blue (3) -> 90°\n• No Ball (4) -> 180°\nmoveToPose(DROP_FOREARM=170°, DROP_WRIST=170°)
  }

  STATE_DELIVER --> STATE_DROP : Aligned over target drop bin

  state "STATE_DROP (Release Object)" as STATE_DROP {
    [*] --> ReleaseGripper
    ReleaseGripper : moveServoSmooth(hand, HAND_OPEN = 170°)\ndelay(DROP_HOLD_MS = 500ms)
  }

  STATE_DROP --> STATE_RESET : Object released

  state "STATE_RESET (Return to Scan Home)" as STATE_RESET {
    [*] --> HomeSequence
    HomeSequence : 1. moveToPose(CARRY_FOREARM=170°, CARRY_WRIST=170°)\n2. moveServoSmooth(elbow, ELBOW_SCAN_START = 0°)\n3. moveToPose(SCAN_FOREARM=80°, SCAN_WRIST=55°)\n4. hand.write(170°), detectedColor = -1\n5. resetColorTracking(), delay(150ms)
  }

  STATE_RESET --> STATE_SCAN : Ready for next cycle
```

---

## 5. Hardware & Upload Fault Tree (`docs/upload-diagnosis-and-problems.md`)

```mermaid
flowchart TD
  TOP["Symptom: Upload Fails on Arduino Uno\n• 'Warning: attempt 1 of 10: not in sync: resp=0x00'\n• 'Error: unable to open port COM3 for programmer arduino'\n• Sketch Compiles Cleanly: 8,820 B Flash (27%) | 911 B SRAM (44%)"]

  TOP --> C1["Branch A: COM3 Port Contention\n(Priority #1 Root Cause)"]
  TOP --> C2["Branch B: UART D0/D1 Pin Hijacking\n(Priority #2 Root Cause)"]
  TOP --> C3["Branch C: GPIO Multi-Driver Pin Collision\n(Priority #3 Root Cause)"]
  TOP --> C4["Branch D: Bootloader Reset Timing & USB Hardware\n(Priority #4 Root Cause)"]

  subgraph B_PORT["1. Serial Port Lock Analysis"]
    C1 --> P1["Multiple Arduino IDE 2.x instances\nor serial helper processes running"]
    C1 --> P2["Serial Monitor / Serial Plotter\nleft open holding COM3 handle"]
    C1 --> P3["Python Serial Bridge actively\nconnected to COM3 during flash"]
    P1 & P2 & P3 --> FIX_PORT["Fix: Close all extra IDE windows,\nSerial Monitor, and Python bridge;\nunplug/replug USB to release COM3"]
  end

  subgraph B_UART["2. Hardware UART Pin Conflict (Invalid Map)"]
    C2 --> U1["Attempted Assignment: HAND_PIN = D1 (TX)\nD0 (RX) & D1 (TX) carry USB-to-Serial\nATmega16U2 / CH340 bootloader traffic"]
    U1 --> U2["Servo load on D1 corrupts STK500\nhandshake -> 'not in sync: resp=0x00'"]
    U2 --> FIX_UART["Fix: Strictly reserve D0 & D1 for UART;\nrelocate HAND_PIN -> D4"]
  end

  subgraph B_COLLISION["3. Servo vs. RGB LED Pin Collisions"]
    C3 --> K1["Attempted Assignment: WRIST_PIN = D5\nCollides with PIN_LED_R = D5"]
    C3 --> K2["Attempted Assignment: FOREARM_PIN = D6\nCollides with PIN_LED_B = D6"]
    K1 & K2 --> K3["Electrical contention & timer/GPIO clobbering:\none pin cannot drive both a Servo PWM signal\nand an RGB illumination LED"]
    K3 --> FIX_PINS["Fix: Enforce Verified Safe Pin Map\n• Servos: Hand=D4, Wrist=D7, Forearm=D10, Elbow=D12\n• Ultrasonic: TRIG=D2, ECHO=D3\n• RGB LED: R=D5, G=D8, B=D6 | Photo=A3\n• 74HC595: DATA=D9, CLK=D11, LATCH=D13"]
  end

  subgraph B_BOOT["4. Physical Layer & Bootloader Timing"]
    C4 --> T1["Missed auto-reset DTR pulse window\non ATmega328P optiboot"]
    C4 --> T2["Charge-only USB cable, unstable USB hub,\nor wrong board/bootloader profile"]
    T1 & T2 --> FIX_BOOT["Fix: Select 'Arduino Uno' on 'COM3',\nuse direct data-rated USB port,\npress hardware RESET as upload starts"]
  end

  FIX_PORT & FIX_UART & FIX_PINS & FIX_BOOT --> VERIFIED["Verified Operational State\n• Zero pin overlaps across all 13 signals (D2..D13, A3)\n• Clean STK500 upload & 115200 baud telemetry stream"]
```
