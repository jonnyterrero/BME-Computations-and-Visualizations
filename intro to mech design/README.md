# Intro to Mechatronic Design — Embedded Systems, 4-DOF Robotics & Sensor-Actuator Control

Comprehensive engineering repository, analytical derivations, finite state machines (FSMs), 180-DPI technical diagrams, and interactive browser simulators for **Intro to Mechatronic Design** (`ATmega328P / Arduino Uno`, 85+ verified sketches across 6 subsystems):

- **Interactive Course Workbench (`index.html`)**: [Open `index.html`](./index.html) | **GitHub Pages**: [`jonnyterrero.github.io/Intro-to-Mech-Design/`](https://jonnyterrero.github.io/Intro-to-Mech-Design/) | **Cross-Course Mirror**: [`jonnyterrero.github.io/BME-Computations-and-Visualizations/intro to mech design/index.html`](https://jonnyterrero.github.io/BME-Computations-and-Visualizations/intro%20to%20mech%20design/index.html)
  1. **Tab 1 — System Architecture & ATmega328P Pin Matrix**: Interactive 20-pin (`D0–D13`, `A0–A5`) hardware timer (`Timer0`, `Timer1`, `Timer2`), SAR ADC multiplexer, and conflict resolution explorer.
  2. **Tab 2 — Final Project: Ball-Sorting FSM & 3D RGB Classifier**: Interactive 13-step cycle scrubber (`S0–S12`), turret station geometry, multi-axis servo trajectories, and 3D Euclidean nearest-neighbor RGB photoresistor classifier (`d² = ΔG² + ΔR² + ΔB²`).
  3. **Tab 3 — 4-DOF Robotic Arm: Analytical Planar IK & Anti-Jitter Filter**: Real-time 2-link Law of Cosines + base rotation solver (`arm_kinematics.h`: $L_1=100\text{ mm}, L_{\text{eff}}=80\text{ mm}, z_0=50\text{ mm}$), reachable workspace annulus ($D \in [22, 171]\text{ mm}$), and live EMA + slew-rate anti-jitter simulator.
  4. **Tab 4 — Mechatronics Labs: 74HC595 TDM, PWM 4V Comparator, HC-SR04 & Steppers**: 4-digit time-division multiplexing (`0000–0628 mm`), `ADC = 819` ($4.00\text{ V}$) voltage comparator, ultrasonic time-of-flight zone triggers, and `28BYJ-48` half-step/wave-drive + `KYLEauto` trajectories.
  5. **Tab 5 — All 14 Engineering Figures Gallery**: Full-resolution 180-DPI publication figures with category filter and lightbox zoom.
- **Standalone Interactive Simulators**:
  - **Final Project Ball-Sort FSM & RGB Classifier**: [`ball-sort-fsm.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) ([local](./ball-sort-fsm.html) · [embed fragment](./visuals/live-html-visuals/final-project-ball-sort-live.html))
  - **4-DOF Robotic Arm Inverse Kinematics & Anti-Jitter Filter**: [`robotic-arm-ik.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/robotic-arm-ik.html) ([local](./robotic-arm-ik.html) · [embed fragment](./visuals/live-html-visuals/robotic-arm-ik-workspace-live.html))
  - **Mechatronics Labs (74HC595, PWM, HC-SR04, 28BYJ-48 & KYLEauto)**: [`mechatronics-labs.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) ([local](./mechatronics-labs.html) · [embed fragment](./visuals/live-html-visuals/mechatronics-labs-live.html))

---

## Course Directory & Interactive Visualization Navigation

| Directory / Module | Scope & Primary Firmware | Architecture & Diagrams | Live Interactive Simulator |
| :--- | :--- | :--- | :--- |
| **[`final-project/`](./final-project/)** | 22 sketches (`v1`–`v5`, `ball_sort_integrated.ino`, `testfinal_code1.ino`): 3-Phase Audit → Feasibility → 4-Step In-Place Swap-Repair FSM, EEPROM `0xB011C0DE`, 3D RGB classifier | [`final-project/README.md`](./final-project/README.md) · [`DIAGRAMS.md`](./final-project/DIAGRAMS.md) | [Launch Ball-Sort Simulator](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) |
| **[`final_project_final_code/`](./final_project_final_code/)** | Production release (`final_project_final_code.ino`): 7-station EEPROM calibration, arbitrary user target sequence (`BRYG`), 4-slot analog presence audit (`A0,A1,A2,A4`) | [`final_project_final_code/README.md`](./final_project_final_code/README.md) · [`DIAGRAMS.md`](./final_project_final_code/DIAGRAMS.md) | [Launch Ball-Sort Simulator](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) |
| **[`robotic-arm/`](./robotic-arm/)** | 37 sketches across Gen 1 (Manual), Gen 2 (`Robotic_arm_no_jitters.ino`, `05_polished_potentiometer.ino`), Gen 3 (`v3_pick_and_place.ino`), Gen 4 (`v4_ik_pick_and_place.ino`, `arm_kinematics.h`) | [`robotic-arm/README.md`](./robotic-arm/README.md) · [`DIAGRAMS.md`](./robotic-arm/DIAGRAMS.md) | [Launch 4-DOF IK Simulator](https://jonnyterrero.github.io/Intro-to-Mech-Design/robotic-arm-ik.html) |
| **[`labs/`](./labs/)** | 13 lab modules (28 sketches): Lab 1 (`mech_lab_final`), Lab 2 (`mech_design_lab_2_pt2_final`), Lab 3 (`mech_design_lab_3`), Lab 4 (`4_digit_seven_segment_collection`, `mech_lab_4_motor_rotation`), `LED`, `linear_distance_display`, `motor_bidirectional`, `KYLEauto` | [`labs/README.md`](./labs/README.md) (plus 13 subfolder `README.md`s) | [Launch Mechatronics Labs Simulator](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) |
| **[`03_App-Development-Framework/`](./03_App-Development-Framework/final-projects/arm-handoff-system/)** | Full-stack 5-layer hardware-to-web handoff system (`arm-handoff-controller.ino` @ `115200 baud` → Python Serial Bridge → FastAPI + SQLite/PostgreSQL → React/Next.js dashboard) | [`arm-handoff-system/README.md`](./03_App-Development-Framework/final-projects/arm-handoff-system/README.md) · [`DIAGRAMS.md`](./03_App-Development-Framework/final-projects/arm-handoff-system/DIAGRAMS.md) | [Open Workbench Overview](https://jonnyterrero.github.io/Intro-to-Mech-Design/#overview) |
| **[`visuals/`](./visuals/)** | All 14 high-resolution `180 DPI` engineering figures (`matplotlib` generators), Cursor Canvas (`intro-to-mech-design-visuals.canvas.tsx`), and live HTML visuals | [`VISUAL_ARCHITECTURE_INDEX.md`](./VISUAL_ARCHITECTURE_INDEX.md) | [Open 14-Figure Lightbox Gallery](https://jonnyterrero.github.io/Intro-to-Mech-Design/#gallery) |

## Regenerating All 14 Engineering Figures

All 14 PNG figures (`180 DPI`) are generated reproducibly using Python and `matplotlib`:

```bash
python visuals/architecture/generate_architecture_visuals.py
python visuals/final-project/generate_final_project_visuals.py
python visuals/robotic-arm/generate_visuals.py
python visuals/labs-displays-leds/generate_displays_leds_visuals.py
python visuals/labs-sensors-motors/generate_visuals.py
python visuals/labs-core-kyleauto/generate_core_kyleauto_visuals.py
```

---

## 1. Master Repository Architecture, Full-Stack Handoff & ATmega328P Pin Matrix (`visuals/architecture/`)

The repository spans **4 primary engineering pillars** (`labs/`, `robotic-arm/`, `final-project/`, and `03_App-Development-Framework/`) targeting the **ATmega328P (`Arduino Uno`, `16 MHz`, `32 KB` Flash, `2 KB` SRAM, `1 KB` EEPROM)**. Because complex mechatronic systems simultaneously drive 4 hobby servos (`50 Hz` PPM), a `74HC595` shift-register 7-segment display, an active 3-channel RGB optical reflectance chamber, an `HC-SR04` ultrasonic sensor, and 4 analog holder presence sensors, strict hardware timer and pin de-confliction is required:

1. **Timer1 PWM Hijack (`D9`, `D10`)**: Attaching any `Servo` instance on the ATmega328P configures 16-bit `Timer1` as a 50 Hz compare-match interrupt scheduler, disabling `analogWrite()` hardware PWM on `D9` and `D10` and causing severe jitter when `D9` is shared with high-rate ADC reads. In `Robotic_arm_no_jitters.ino` and `v3_pick_and_place.ino`, the wrist/second servo is relocated from `D9` to `D3` (`Timer2`).
2. **Hardware UART Reservation (`D0 RX`, `D1 TX`)**: Assigning a servo (`HAND_PIN = D1` in `arm_v5_arm_only.ino`) or sensor to `D0/D1` corrupts `avrdude` STK500 bootloader synchronization (`resp=0x00`). Moving the gripper servo to `D4`, `D10`, or `D11` restores deterministic flashing and `115200 baud` telemetry.
3. **Shift-Register Bus Compression (`12 GPIOs → 7 GPIOs`)**: Driving a 4-digit 7-segment display directly requires 12 pins (8 segments + 4 digit commons). Inserting a `74HC595` serial-in, parallel-out (SIPO) shift register (`LATCH=D2, DATA=D3, CLK=D4`) compresses the 8 segment anodes onto a 3-wire bus, freeing `D9–D12` for the `ULN2003` stepper driver or 4-DOF servos.

| ATmega328P Pin | Port / Timer / ADC | Core Labs (`labs/`) | 4-DOF Robotic Arm (`robotic-arm/`) | Final Project (`ball_sort_integrated`) | App Framework (`arm-handoff-controller`) |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **`D0` / `D1`** | `PD0/PD1` (`UART`) | `9600 baud` Serial Debug | `9600/115200` Telemetry | Interactive CLI (`t,a,s,r,v,p,?`) | `115200 baud` Telemetry → Python Bridge |
| **`D2`** | `PD2` (`INT0`) | `74HC595 LATCH` / Red LED / Btn 1 | `HC-SR04 TRIG` (`10 µs` pulse) | `74HC595 LATCH` (`RCLK`) | `HC-SR04 TRIG` (`10 µs` pulse) |
| **`D3 (~)`** | `PD3` (`Timer2 OC2B`) | `74HC595 DATA` / Red PWM / `KYLEauto` Waist | **Wrist Servo (`Timer2` Jitter Fix)** | `74HC595 DATA` (`SER`) | `HC-SR04 ECHO` (`pulseIn`) |
| **`D4`** | `PD4` (`GPIO`) | `74HC595 CLK` / Green LED | `HC-SR04 ECHO` (`pulseIn`) | `74HC595 CLK` (`SRCLK`) | **Hand / Gripper Servo** (`170°/115°`) |
| **`D5 (~)`** | `PD5` (`Timer0 OC0B`) | Digit 4 (`D4`) / Blue PWM / `KYLEauto` Shoulder | **Base / Elbow Servo** (`0°–180°`) | **Elbow / Base Servo** (`0°–180°`) | RGB Sensor **Red LED** (`300 ms`) |
| **`D6 (~)`** | `PD6` (`Timer0 OC0A`) | Digit 3 (`D3`) / Green PWM / `KYLEauto` Wrist | Potentiometer Roll Servo (`D6`) | **Forearm / Lift Servo** (`45°–170°`) | RGB Sensor **Blue LED** (`300 ms`) |
| **`D7`** | `PD7` (`GPIO`) | Digit 2 (`D2`) / Red Strobe / Btn Reset | **Hand / Gripper Servo** (`0°–110°`) | RGB Sensor **Red LED** (`300 ms`) | **Wrist Pitch Servo** (`55°–170°`) |
| **`D8`** | `PB0` (`ICP1`) | Digit 1 (`D1`) / Green Strobe | Status Indicator | RGB Sensor **Green LED** (`300 ms`) | RGB Sensor **Green LED** (`300 ms`) |
| **`D9 (~)`** | `PB1` (`Timer1 OC1A`) | Stepper `IN1` / Yellow PWM / Servo Sweep | Legacy Wrist Servo (`Timer1`) | **Wrist / Reach Servo** (`55°–170°`) | `74HC595 DATA` (`SER`) |
| **`D10 (~)`** | `PB2` (`Timer1 OC1B`) | Stepper `IN2` / `KYLEauto` `TRIG` | UpperArm Servo (`Working_robotic_arm`) | **Hand / Gripper Servo** (`35°/85°`) | **Forearm Pitch Servo** (`45°–170°`) |
| **`D11 (~)`** | `PB3` (`Timer2 OC2A`) | Stepper `IN3` / LED 3 / `KYLEauto` `ECHO` | **Forearm Servo** (`15°–165°`) | Hand Servo (`testfinal_code1` / `v5`) | `74HC595 CLK` (`SRCLK`) |
| **`D12`** | `PB4` (`MISO`) | Stepper `IN4` / Blue Strobe / `HC-SR04 TRIG` | Shoulder Servo (`Working_robotic_arm`) | RGB Sensor **Blue LED** (`300 ms`) | **Elbow Base Yaw Servo** (`0°–180°`) |
| **`D13`** | `PB5` (`SCK`) | Status LED / `HC-SR04 ECHO` | Heartbeat LED | Diagnostic Status | `74HC595 LATCH` (`RCLK`) |
| **`A0–A2, A4`** | `PC0–PC2, PC4` (`ADC`) | `A0` Potentiometer (`0–1023`, `4V = 819`) | 4x Joysticks / Potentiometers (`A0–A5`) | **4x Holder Presence Sensors** (`>500`) | Reserved / Expansion |
| **`A3`** | `PC3` (`ADC3`) | Optical Color Chamber Photoresistor | Gripper Potentiometer (`A3`) | **Color Pad Photoresistor** (`10×5ms`) | **Color Pad Photoresistor** (`10×5ms`) |

### Figure 1 — Master Repository Architecture & ATmega328P Pin Allocation Matrix

![Figure 1: Master Repository Architecture and Pin Matrix](./visuals/architecture/repo_master_architecture_and_pin_matrix.png)

### Figure 2 — Arm Handoff System: 5-Layer Full-Stack Telemetry Architecture & 9-State FSM

![Figure 2: Arm Handoff Full-Stack Architecture](./visuals/architecture/arm_handoff_fullstack_architecture.png)

---

## 2. Final Project — Autonomous Ball-Sorting Robotic Arm & 3D RGB Classifier (`visuals/final-project/`)

- **Interactive Simulator**: [Open `ball-sort-fsm.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html) | **Folder Documentation**: [`final-project/README.md`](./final-project/README.md) & [`final_project_final_code/README.md`](./final_project_final_code/README.md)

The culminating ball-sorting system (`ball_sort_integrated.ino`, `final_project_final_code.ino`, `testfinal_code1.ino`, and `arm_v4/v5_holder.ino`) combines **EEPROM-persisted 7-station pose & 5-class color calibration** (`magic = 0xB011C0DE`) with a deterministic **3-Phase Audit → Feasibility → 4-Step In-Place Swap-Repair** finite state machine:

1. **Active 3D RGB Optical Reflectance & Nearest-Neighbor Classification**:
   - The sensor pad sequentially strobes **Green (`D8`)**, **Red (`D7`/`D5`)**, and **Blue (`D12`/`D6`)** LEDs (`300 ms` ON settle, `10 × 5 ms` ADC average on `A3`, `100 ms` OFF cooldown $\approx 1.35\text{ s/scan}$), yielding a 3D feature vector $\mathbf{x} = [G_{\text{adc}}, R_{\text{adc}}, B_{\text{adc}}]^T \in [0, 1023]^3$.
   - Classification minimizes the squared 3D Euclidean distance against the 5 calibrated EEPROM centroids $\mathbf{c}_i = \texttt{saved}[i]$ ($i \in \{0:\text{Yellow}, 1:\text{Green}, 2:\text{Red}, 3:\text{Blue}, 4:\text{No Ball}\}$):
     $$\hat{i} = \arg\min_{i \in \{0..4\}} \|\mathbf{x} - \mathbf{c}_i\|_2^2 = \arg\min_{i \in \{0..4\}} \Bigl[(G - G_i)^2 + (R - R_i)^2 + (B - B_i)^2\Bigr]$$
   - A temporal consistency debounce filter requires **`REQUIRED_STABLE = 3` consecutive identical nearest-neighbor classifications** (plus $d^2 \le 8000$ in `v4`) before locking the class and shifting out the `74HC595` (`LSBFIRST`) 7-segment glyph (`'y'=0x76`, `'g'=0xBE/0xF6`, `'r'=0x0A`, `'b'=0x3E`, `'?'=0xCB`).
2. **Claw Optical Backoff (`+10°` Forearm / `-10°` Wrist)**:
   - After placing a ball on the sensor pad (`Shoulder=70°, Forearm=45°, Wrist=98°`) and opening the gripper (`170°`), the arm retracts to `(70°, 55°, 88°)` for `250 ms` so the servo claw fingers do not cast shadows or reflect stray RGB light onto the `A3` photoresistor.
3. **3-Phase Audit, Inventory Feasibility & 4-Step Swap Dance**:
   - **Phase 1 (Audit)**: Verifies all 4 holder slots (`A0, A1, A2, A4 > 500`), picks each ball (`holderPose[i] → sensorPose`), classifies its color (`holderColor[i]`), and restores it to `holderPose[i]`.
   - **Phase 2 (Feasibility)**: Computes available inventory $\text{total}[c] = 1_{\text{dispenser}} + \sum_{i=0}^3 \mathbb{I}(\text{holderColor}[i] == c)$ and verifies $\text{total}[c] \ge \text{need}[c]$ for the user's target sequence (e.g., `BRYG`).
   - **Phase 3 (4-Step Swap Dance)**: For each mismatched slot $i$ ($\text{holderColor}[i] \ne \text{targetColor}[i]$), pulls candidate balls from `dispenserPickupPose` (`D: 4 → 3`) to `sensorPose`. Non-matching balls recycle via `dispenserReturnPose` (`D: 3 → 4`). Once the target ball is found, it **waits on the sensor pad** while the arm picks the wrong ball from `holderPose[i]`, returns it to `dispenserReturnPose` (`D: 3 → 4`), and transfers the target ball from `sensorPose` into `holderPose[i]`.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> BOOT_INIT : Power On (EEPROM 0xB011C0DE)
    BOOT_INIT --> SERIAL_IDLE : Home (90°, 90°, 90°, OPEN)
    SERIAL_IDLE --> CAL_COLORS : cmd 't' (5x RGB Centroids)
    SERIAL_IDLE --> CAL_ARM_POSES : cmd 'a' (7x Station Poses)
    SERIAL_IDLE --> SET_TARGET : cmd 's' (e.g. "BRYG")
    CAL_COLORS --> SERIAL_IDLE
    CAL_ARM_POSES --> SERIAL_IDLE
    SET_TARGET --> SERIAL_IDLE
    SERIAL_IDLE --> PHASE_1_AUDIT : cmd 'r' (Run Full Cycle)
    PHASE_1_AUDIT --> PHASE_2_FEASIBILITY : 4 Slots Audited (A0,A1,A2,A4 > 500)
    PHASE_2_FEASIBILITY --> PHASE_3_REPAIR : total[c] >= need[c] Verified
    PHASE_3_REPAIR --> SERIAL_IDLE : 4-Step Swap Dance Complete
```

### Figure 3 — Final Project 3-Phase Audit, Feasibility & Swap-Repair FSM Architecture

![Figure 3: Final Project FSM Architecture](./visuals/final-project/final_project_fsm_architecture.png)

### Figure 4 — Multi-Axis Servo Trajectory Profiles Across Sorting Stations

![Figure 4: Final Project Servo Trajectories](./visuals/final-project/final_project_servo_trajectories.png)

### Figure 5 — Active RGB Optical Reflectance Pipeline & 3D Euclidean Classifier

![Figure 5: Final Project Color Sensor Pipeline](./visuals/final-project/final_project_color_sensor_pipeline.png)

---

## 3. 4-DOF Robotic Arm — Analytical Planar Inverse Kinematics & Anti-Jitter Filtering (`visuals/robotic-arm/`)

- **Interactive Simulator**: [Open `robotic-arm-ik.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/robotic-arm-ik.html) | **Folder Documentation**: [`robotic-arm/README.md`](./robotic-arm/README.md)

The `robotic-arm/` subsystem spans **37 sketches across 4 evolutionary generations**, culminating in the closed-form polar/3D inverse kinematics engine (`arm_kinematics.h` and `v4_ik_pick_and_place.ino`):

1. **Cylindrical Projection & Reachable Workspace Annulus**:
   - Given a 3D target $(x, y, z)$ or polar target $(r, \theta_{\text{base}}, z)$ with forearm link $L_1 = 100.0\text{ mm}$, effective wrist+gripper link $L_{\text{eff}} = 80.0\text{ mm}$, and shoulder pivot height $z_0 = 50.0\text{ mm}$:
     $$r = \sqrt{x^2 + y^2}, \qquad z' = z - z_0, \qquad D = \sqrt{r^2 + (z')^2}$$
   - To avoid outer colinear singularities ($L_1 + L_{\text{eff}} = 180\text{ mm}$) and inner self-collisions ($|L_1 - L_{\text{eff}}| = 20\text{ mm}$), `arm_kinematics.h` enforces safety margins (`0.95` outer, `1.10` inner):
     $$D_{\min} = 22.0\text{ mm} \le D \le 171.0\text{ mm} = D_{\max}, \qquad r \ge 10.0\text{ mm}, \qquad z \ge 0.0\text{ mm}$$
2. **2-Link Planar Law of Cosines & Calibration Transform**:
   - The interior elbow bend $q_2$ and shoulder elevation $q_1$ (Elbow-Up configuration $q_2 \le 0$) are solved analytically via:
     $$\cos(q_2) = \mathrm{clamp}\!\left(\frac{D^2 - L_1^2 - L_{\text{eff}}^2}{2\,L_1\,L_{\text{eff}}},\,-1,\,1\right), \qquad q_2 = -\arccos(\cos q_2)$$
     $$\alpha = \mathrm{atan2}(z', r), \qquad \beta = \mathrm{atan2}\!\left(L_{\text{eff}}\sin q_2,\, L_1 + L_{\text{eff}}\cos q_2\right), \qquad q_1 = \alpha - \beta$$
   - Geometric angles convert to physical servo commands via calibrated offsets (`OFFSET = 105.0°`, `DIR = -1.0`):
     $$\theta_{\text{elbow}} = \mathrm{round}(\theta_{\text{base}}), \qquad \theta_{\text{forearm}} = \mathrm{round}(105.0^\circ - q_1), \qquad \theta_{\text{wrist}} = \mathrm{round}(105.0^\circ - q_2)$$
3. **Multi-Stage Anti-Jitter Signal Conditioning (`Robotic_arm_no_jitters.ino` & `05_polished_potentiometer.ino`)**:
   - **Stage 1 (`stableRead`)**: Dummy `analogRead(pin)` flushes residual charge on the ATmega328P sample-and-hold capacitor when multiplexing across `A0–A5`.
   - **Stage 2 (EMA Low-Pass Filter)**: First-order recursive smoothing $y[k] = \alpha\,x[k] + (1-\alpha)\,y[k-1]$ with $\alpha = 0.08$ ($f_c \approx 0.66\text{ Hz}$ at $50\text{ Hz}$ loop) for potentiometers and $\alpha = 0.30$ ($f_c \approx 2.8\text{ Hz}$) for joysticks.
   - **Stage 3 (Deadband & Slew-Rate Limiter)**: Suppresses wiper micro-tremors ($|e| < 2^\circ$ or joystick center `[340..680]`) and bounds angular velocity to $|\Delta\theta| \le 2^\circ / 20\text{ ms} = 100^\circ/\text{s}$.

| Waypoint / State | Polar Target $(r, \theta, z, \phi)$ | Solved Servo $(E, F, W, H)$ (`v4_ik`) | `v3_pick_and_place` $(E, F, W, H)$ | `robotic_arm_fsm_v2` $(E, F, W, H)$ |
| :--- | :--- | :---: | :---: | :---: |
| **1. Home / Reset** | $(70\text{ mm}, 0^\circ, 90\text{ mm}, 0^\circ)$ | $(0^\circ, 29^\circ, 173^\circ, 0^\circ)$ | $(0^\circ, 45^\circ, 90^\circ, 0^\circ)$ | $(0^\circ, 45^\circ, 150^\circ, 0^\circ)$ |
| **2. Scan Sweep** | $(180\text{ mm}, 0^\circ\!\leftrightarrow\!135^\circ, 50\text{ mm}, \text{FREE})$ | $(0^\circ\!\leftrightarrow\!135^\circ, 105^\circ, 105^\circ, 0^\circ)$ | $(0^\circ\!\leftrightarrow\!135^\circ, 45^\circ, 90^\circ, 0^\circ)$ | $(0^\circ\!\leftrightarrow\!135^\circ, 45^\circ, 150^\circ, 0^\circ)$ |
| **3. Approach Target** | $(r_{\text{det}}, \theta_{\text{det}}, 30\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 107^\circ, 169^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 90^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 150^\circ, 0^\circ)$ |
| **4. Pickup / Lower** | $(r_{\text{det}}, \theta_{\text{det}}, 0\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 126^\circ, 159^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 170^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 105^\circ, 60^\circ, 0^\circ)$ |
| **5. Close Grip (`jointHold`)** | Hold $(r_{\text{det}}, \theta_{\text{det}}, 0\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 126^\circ, 159^\circ, 110^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 170^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 105^\circ, 60^\circ, 90^\circ)$ |
| **6. Lift Payload** | $(r_{\text{det}}, \theta_{\text{det}}, 60\text{ mm}, \text{FREE})$ | $(\theta_{\text{det}}, 107^\circ, 169^\circ, 110^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 40^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 150^\circ, 90^\circ)$ |
| **7. Transfer & Drop** | $(80\text{ mm}, 170^\circ, 100\text{ mm}, -45^\circ)$ | $(170^\circ, 29^\circ, 172^\circ, 0^\circ)$ | $(180^\circ, 45^\circ, 130^\circ, 0^\circ)$ | $(180^\circ, 45^\circ, 90^\circ, 0^\circ)$ |

### Figure 6 — 4-DOF Planar Inverse Kinematics Geometry & Reachable Workspace Envelope

![Figure 6: Robotic Arm IK Geometry and Workspace](./visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png)

### Figure 7 — Anti-Jitter Signal Conditioning & Slew-Rate Limiting Pipeline

![Figure 7: Robotic Arm Jitter Suppression Pipeline](./visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png)

### Figure 8 — Autonomous 9-State Ultrasonic Pick-and-Place Multi-Servo Timeline

![Figure 8: Robotic Arm FSM Pick and Place Timeline](./visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png)

---

## 4. Displays, 74HC595 Shift Registers & PWM LED Voltage Control (`visuals/labs-displays-leds/`)

- **Interactive Simulator**: [Open `mechatronics-labs.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | **Folder Documentation**: [`labs/4_digit_seven_segment_collection/README.md`](./labs/4_digit_seven_segment_collection/README.md), [`labs/led_display_final_working/README.md`](./labs/led_display_final_working/README.md), [`labs/LED/README.md`](./labs/LED/README.md)

1. **4-Digit 7-Segment Time-Division Multiplexing (TDM) & Anti-Ghosting Latch Sequence**:
   - `refreshDisplay()` runs at $>1\text{ kHz}$ (`>250 Hz` per digit for flicker-free persistence of vision):
     1. Blank all 4 common-cathode digit select pins (`D8, D7, D6, D5 = HIGH`) **before** shifting to prevent inter-digit ghosting.
     2. Pull `LATCH_PIN` (`D2`) `LOW`, shift out `SEGMENT_TABLE[digits[currentDigit]]` via `shiftOut(D3, D4, MSBFIRST, mask)`, and pulse `LATCH_PIN` `HIGH`.
     3. Enable only the active digit cathode (`digitalWrite(digitPins[currentDigit], LOW)`) and advance `currentDigit = (currentDigit + 1) % 4`.
2. **PWM Effective Voltage & `4.00 V` (`ADC = 819`) Threshold Comparator (`PWM_LED_Voltage_Control.ino`)**:
   - The 10-bit ADC (`analogRead(A0)`) quantizes $V_{\text{in}} \in [0, 5.0\text{ V}]$ with resolution $4.88\text{ mV/LSB}$. The exact $4.00\text{ V}$ threshold count and effective PWM output voltage are:
     $$\text{ADC}_{4\text{V}} = \mathrm{round}\!\left(\frac{4.00\text{ V}}{5.00\text{ V}} \times 1023\right) = 819, \qquad V_{\text{eff}} = D \cdot V_{CC} = \frac{\text{PWM}}{255} \times 5.00\text{ V}$$
   - In `PWM_LED_Pulse.ino` and `PWM_LED_RedBlue_Pulse.ino`, peak brightness is capped at `MAX_PWM_VALUE = 204` ($V_{\text{eff}} = \frac{204}{255}\times 5.0\text{ V} = 4.00\text{ V}$, $80\%$ duty cycle).

### Figure 9 — 7-Segment Bitmask Table, 4-Digit TDM Strobe Timing & 74HC595 Bus Compression

![Figure 9: 7-Segment Multiplexing and 74HC595 Shift Register](./visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

### Figure 10 — PWM Duty-Cycle Waveforms, 4.00V Comparator & Triangular Breathing Ramp

![Figure 10: PWM LED Waveforms and Voltage Control](./visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png)

---

## 5. Ultrasonic Time-of-Flight Sensors & Stepper Motor Kinematics (`visuals/labs-sensors-motors/`)

- **Interactive Simulator**: [Open `mechatronics-labs.html`](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | **Folder Documentation**: [`labs/linear_distance_display/README.md`](./labs/linear_distance_display/README.md), [`labs/motor_bidirectional/README.md`](./labs/motor_bidirectional/README.md), [`labs/mech_lab_4_motor_rotation/README.md`](./labs/mech_lab_4_motor_rotation/README.md)

1. **`HC-SR04` Acoustic Time-of-Flight & 4-Zone Spatial Actuation (`ultrasonic_distance_triggers.ino` & `ultrasonic_servo_led.ino`)**:
   - A $10\ \mu\text{s}$ `TRIG` pulse emits an 8-cycle $40\text{ kHz}$ ultrasonic burst. Measuring the `ECHO` high duration $t_{\mu\text{s}}$ yields one-way target distance ($v_s \approx 340\text{ m/s} = 0.034\text{ cm/}\mu\text{s}$):
     $$d_{\text{cm}} = \frac{t_{\mu\text{s}} \times 0.034}{2}$$
   - **Zone 1 (`< 10 cm`)**: Red LED (`D2`) blinks (`300 ms`), Servo (`D9`) moves to `30°` (`triggers.ino`) or sweeps `0° ↔ 180°` (`±10°/step` in `servo_led.ino`).
   - **Zone 2 (`10–20 cm`)**: Yellow LED (`D3`) blinks (`300 ms`), Servo moves to `90°` (`triggers.ino`) or `180°` (`servo_led.ino`).
   - **Zone 3 (`20–30 cm` Deadband)**: All LEDs `LOW`, Servo holds `90°`.
   - **Zone 4 (`≥ 30 cm` Safe)**: Green LED (`D4`) steady `HIGH`, Servo holds `90°`.
2. **`28BYJ-48` Stepper Linear Arc-Length Display (`linear_distance_display.ino`) & Bidirectional Profiles**:
   - Driving a pulley of radius $r = 50.0\text{ mm}$ ($C = 2\pi r \approx 314.16\text{ mm/rev}$) at $2048\text{ steps/rev}$ yields linear travel:
     $$d_{\text{mm}}(s) = s \cdot \frac{2\pi r}{2048} \approx 0.1534\text{ mm/step} \implies 2\text{ revs } (4096\text{ steps}) = 628\text{ mm}$$
   - At `delayValue = 2 ms` ($500\text{ steps/s}$), rotor speed is $\omega = \frac{500}{2048}\times 60 \approx 14.65\text{ RPM}$ ($4.096\text{ s/rev}$, $12.288\text{ s}$ for 3 revolutions $\pm 1080^\circ$), separated by mandatory `2000 ms` de-energized coast dwells (`allPinsLow()`).

### Figure 11 — HC-SR04 Ultrasonic Time-of-Flight Waveforms & 4-Zone Spatial Actuator Map

![Figure 11: Ultrasonic Distance Zones and Timing](./visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png)

### Figure 12 — Bidirectional Motor/Stepper Velocity, Position & 8-Phase vs. 4-Phase Coil Matrices

![Figure 12: Motor and Stepper Control Profiles](./visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png)

---

## 6. Core Labs 1–3 Progression & `KYLEauto` Autonomous Arm (`visuals/labs-core-kyleauto/`)

- **Folder Documentation**: [`labs/mech_lab_final/README.md`](./labs/mech_lab_final/README.md), [`labs/mech_design_lab_2_pt2_final/README.md`](./labs/mech_design_lab_2_pt2_final/README.md), [`labs/mech_design_lab_3/README.md`](./labs/mech_design_lab_3/README.md), [`labs/KYLEauto/README.md`](./labs/KYLEauto/README.md), [`labs/KYLEauto_root/README.md`](./labs/KYLEauto_root/README.md)

1. **Core Labs 1–3 Debugging & Refactoring Progression**:
   - **Lab 1 (`mech_lab_final`)**: Fixed C++ identifier/case compile errors (`button2pin` vs `button2Pin`, `High` vs `HIGH`) and refactored blocking combinational button branches into an `INPUT_PULLUP` falling-edge modulo-3 state machine (`mech_lab_1_.ino`) alongside the `ADC = 819` ($4.00\text{ V}$) comparator.
   - **Lab 2 (`mech_design_lab_2_pt2_final`)**: Fixed the invalid 2-argument `myservo.write(0, 180)` compile error by introducing stateful incremental sweep variables (`sweepAngle += sweepStep`, bouncing at `0°` and `180°`).
   - **Lab 3 (`mech_design_lab_3`)**: Compared an explicit 8-phase half-step lookup table (`STEP_SEQ[8][4]`, higher dual-coil torque) against a compact modulo-4 wave-drive loop (`i == stepCounter % 4`, lower current + live `9600 baud` revolution logging).
2. **`KYLEauto` vs. `KYLEauto_root` Pin Migration & `20.53 s` 10-Stage Retrieval Sequence**:
   - Migrated servos from mixed digital pins (`D11, D7, D4, D5`) onto dedicated hardware PWM pins (`Waist=D3, Shoulder=D5, Wrist=D6, Claw=D9`) and fixed the `curWr` initialization mismatch (`curWr = 30°` matching `setup()` instead of `80°` vs `50°`, eliminating the $30^\circ$ first-grab jump).
   - Scans `0° ↔ 135°` using `writeMicroseconds(544..2400)` (`0.35° / 10 ms = 35°/s`), locks onto targets in **`4..7 cm`** while treating **`1..3 cm`** as a close-proximity hold deadband, and executes the deterministic 10-stage `grabSequence()` + `returnSequence()` in `20.530 s`.

### Figure 13 — Core Labs 1–3 Architectural Progression, Signal Waveforms & Bug-Fix Analysis

![Figure 13: Core Labs 1 to 3 Progression and Signals](./visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png)

### Figure 14 — `KYLEauto` Hardware PWM Migration, Ultrasonic Deadband & 20.53s Actuation Timeline

![Figure 14: KYLEauto Architecture and Timeline](./visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png)
