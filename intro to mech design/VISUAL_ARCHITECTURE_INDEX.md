# Master Visual Architecture & Engineering Diagram Index (`Intro-to-Mech-Design`)

This index catalogs all **folder-level `DIAGRAMS.md` technical architecture specifications** (Mermaid state machines, sequence diagrams, signal flowcharts, and pin/pose tables) and all **high-resolution `matplotlib` engineering visual PNGs (`180 DPI`)** across the `Intro-to-Mech-Design` repository.

---

## 1. Master Repository & Full-Stack Architecture Visuals (`visuals/architecture/`)

| # | Visual Artifact | File Path | Scope & Technical Contents |
| :-: | :--- | :--- | :--- |
| **1** | **Master Repository Architecture & ATmega328P Pin Matrix** | [`visuals/architecture/repo_master_architecture_and_pin_matrix.png`](visuals/architecture/repo_master_architecture_and_pin_matrix.png) | 4 core repository pillars (`labs/`, `robotic-arm/`, `final-project/`, `03_App-Development-Framework/`), sketch count per module (`85+ .ino` files), ATmega328P hardware timer/ADC resource map (`Timer0`, `Timer1`, `Timer2`, `SAR ADC`, `EEPROM`), and cross-project pin allocation matrix (`D0–D13`, `A0–A5`). |
| **2** | **Arm Handoff System — Full-Stack Architecture & 9-State FSM** | [`visuals/architecture/arm_handoff_fullstack_architecture.png`](visuals/architecture/arm_handoff_fullstack_architecture.png) | 5-layer hardware-to-web pipeline (4x Servos + HC-SR04 + RGB/Photoresistor + 74HC595 $\rightarrow$ `arm-handoff-controller.ino` @ `115200 baud` $\rightarrow$ Python Serial Bridge $\rightarrow$ FastAPI + SQLite/PostgreSQL $\rightarrow$ React/Next.js UI), verified de-conflicted pin/pose table, and 9-state deterministic FSM. |

![Master Repository Architecture and Pin Matrix](visuals/architecture/repo_master_architecture_and_pin_matrix.png)

![Arm Handoff Full-Stack Architecture](visuals/architecture/arm_handoff_fullstack_architecture.png)

---

## 2. Complete Catalog of Rendered Engineering Visuals (`visuals/**/*.png`)

All rendered PNG diagrams are organized into 6 domain subdirectories under `visuals/`:

### 2A. Architecture & Full-Stack Systems (`visuals/architecture/`)
1. [`visuals/architecture/repo_master_architecture_and_pin_matrix.png`](visuals/architecture/repo_master_architecture_and_pin_matrix.png) — Master 4-domain repository taxonomy, sketch distribution bar chart, ATmega328P timer/bus breakdown, and 18-column cross-project pin matrix (`D0–D13`, `A0–A5`).
2. [`visuals/architecture/arm_handoff_fullstack_architecture.png`](visuals/architecture/arm_handoff_fullstack_architecture.png) — End-to-end 5-layer telemetry stack (`arm-handoff-controller.ino` $\rightarrow$ Python Serial Bridge $\rightarrow$ FastAPI `/api/v1/events` $\rightarrow$ React Dashboard), pin/pose reference, and 9-state deterministic FSM.

### 2B. Final Project — Autonomous Ball-Sorting Robotic Arm (`visuals/final-project/`)
3. [`visuals/final-project/final_project_fsm_architecture.png`](visuals/final-project/final_project_fsm_architecture.png) — Integrated 3-Phase **Audit $\rightarrow$ Feasibility $\rightarrow$ 4-Step In-Place Swap-Repair** finite state machine (`ball_sort_integrated.ino` / `final_project_final_code.ino` / `testfinal_code1.ino`) and `v1–v5` fixed-station FSM progression.
4. [`visuals/final-project/final_project_servo_trajectories.png`](visuals/final-project/final_project_servo_trajectories.png) — Multi-axis servo trajectory profiles (`Elbow`, `Forearm`, `Wrist`, `Hand`) across Dispenser Pickup, Color Sensor Pad, Read Backoff (`+10°/-10°`), Holder Slots `0..3` (`110°, 130°, 150°, 170°`), and Reject Bin (`0°`).
5. [`visuals/final-project/final_project_color_sensor_pipeline.png`](visuals/final-project/final_project_color_sensor_pipeline.png) — Active RGB strobe reflectance pipeline (`G=D8, R=D7/D5, B=D12/D6`, `300 ms` ON / `100 ms` OFF, `10x` ADC averaging on `A3`), 3D squared Euclidean nearest-neighbor classifier (`saved[5][3]`), and 3-frame stability debounce (`REQUIRED_STABLE = 3`).

### 2C. 4-DOF Robotic Arm & Analytical Inverse Kinematics (`visuals/robotic-arm/`)
6. [`visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png`](visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png) — 2-link planar Law of Cosines + base rotation geometric solver (`arm_kinematics.h`: $L_1 = 100\text{ mm}$, $L_{2,\text{eff}} = 80\text{ mm}$, $z_0 = 50\text{ mm}$) and 2D $(r, z)$ reachable workspace annulus ($D_{\min} = 22\text{ mm}$, $D_{\max} = 171\text{ mm}$).
7. [`visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png`](visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png) — Comparative signal conditioning pipeline (`Robotic_arm_no_jitters.ino` & `05_polished_potentiometer.ino`): dummy ADC mux read (`stableRead`), EMA low-pass filter ($\alpha = 0.08\text{–}0.30$), deadband (`[340..680]`), slew-rate limiter, and `D9` $\rightarrow$ `D3` Timer1/Timer2 fix.
8. [`visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png`](visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png) — Non-blocking 9-state autonomous ultrasonic pick-and-place timeline (`ST_SCAN` $\rightarrow$ `ST_APPROACH` $\rightarrow$ `ST_CLOSE_GRIP` $\rightarrow$ `ST_LIFT` $\rightarrow$ `ST_ROTATE` $\rightarrow$ `ST_DROP` $\rightarrow$ `ST_HOME` / `ST_HALT`) with Median-of-3 + EWMA sonar filtering.

### 2D. Displays, 74HC595 Shift Registers & PWM LED Control (`visuals/labs-displays-leds/`)
9. [`visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png`](visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png) — 7-segment `A–G` bitmask lookup table (`0–9` & `Y, G, r, b, -`), 4-digit time-division multiplexing (TDM) digit-select strobe timing (`D5–D8`), and `74HC595` 3-wire serial-to-parallel bus compression (`12 pins` $\rightarrow$ `7 pins`).
10. [`visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png`](visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png) — PWM duty-cycle square waves ($25\%, 50\%, 75\%, 100\%$), effective average voltage $V_{\text{eff}} = D \cdot 5.0\text{V}$, $4.00\text{V}$ (`ADC = 819`) comparator state machine (`PWM_LED_Voltage_Control.ino`), and triangular breathing/crossfade profiles.

### 2E. Ultrasonic Time-of-Flight Sensors & Stepper Motors (`visuals/labs-sensors-motors/`)
11. [`visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png`](visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png) — `HC-SR04` acoustic time-of-flight waveform timing (`10 µs` `TRIG`, 8-cycle `40 kHz` burst, `ECHO` pulse width $d_{\text{cm}} = \frac{t_{\mu\text{s}} \times 0.034}{2}$) and 4-zone spatial actuator map (`<10 cm`, `10–20 cm`, `20–30 cm`, `>=30 cm` + `0000..0628 mm` stepper linear display).
12. [`visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png`](visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png) — Bidirectional H-Bridge / `ULN2003` driver state table (`Forward`, `Coast/Dwell 2000 ms`, `Reverse`, `Brake`), angular velocity $\omega(t)$ (`±14.65 RPM`), cumulative position $\theta(t)$ (`±360°` vs. `±1080°`), and 8-phase half-step vs. 4-phase wave-drive coil matrices (`D9–D12`).

### 2F. Core Labs 1–3 Progression & KYLEauto Autonomous Arm (`visuals/labs-core-kyleauto/`)
13. [`visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png`](visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png) — 3-panel comparative progression across Lab 1 (`mech_lab_final`: button pull-up FSM & 4V comparator), Lab 2 (`mech_design_lab_2_pt2_final`: `Servo::write(0,180)` bug fix & `<10 cm` sweep), and Lab 3 (`mech_design_lab_3`: lookup table vs. modulo `for`-loop).
14. [`visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png`](visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png) — `KYLEauto.ino` vs. `KYLEauto_root.ino` pin migration (`D11,D7,D4,D5` $\rightarrow$ hardware PWM `D3,D5,D6,D9`), `curWr` initialization bug fix, `4..7 cm` ultrasonic target lock with `1..3 cm` close-proximity deadband, and `20.53 s` 10-stage `grabSequence()` + `returnSequence()` timeline.

---

## 3. Master Directory of Folder-Level `DIAGRAMS.md` Specifications

| # | Domain | Folder `DIAGRAMS.md` Path | Covered Sketches & Subsystems | Linked Visual PNG(s) |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **App Dev Framework** | [`03_App-Development-Framework/final-projects/arm-handoff-system/DIAGRAMS.md`](03_App-Development-Framework/final-projects/arm-handoff-system/DIAGRAMS.md) | `arm-handoff-controller.ino`, Python Serial Bridge (`COM3 @ 115200`), FastAPI (`/api/v1/events`, `/recent`, `/health`), React Dashboard, STK500 upload fault tree | `arm_handoff_fullstack_architecture.png`<br>`repo_master_architecture_and_pin_matrix.png` |
| **2** | **Final Project** | [`final-project/DIAGRAMS.md`](final-project/DIAGRAMS.md)<br>*(Also in `final_project_final_code/DIAGRAMS.md`)* | `ball_sort_integrated.ino`, `final_project_final_code.ino`, `testfinal_code1.ino`, `arm_v3_merged.ino`, `arm_v4_color_sort.ino`, `arm_v4_holder.ino`, `arm_v5_arm_only.ino`, `arm_v5_holder.ino`, `v1/*` | `final_project_fsm_architecture.png`<br>`final_project_servo_trajectories.png`<br>`final_project_color_sensor_pipeline.png` |
| **3** | **Robotic Arm & IK** | [`robotic-arm/DIAGRAMS.md`](robotic-arm/DIAGRAMS.md) | 37 sketches across Gen 1 (Direct Manual), Gen 2 (`Robotic_arm_no_jitters`, `05_polished_potentiometer`), Gen 3 (`Working_robotic_arm`, `robotic_arm_fsm_complete_v2`, `v3_pick_and_place`), Gen 4 (`v4_ik_pick_and_place`, `arm_kinematics.h`) | `robotic_arm_ik_geometry_workspace.png`<br>`robotic_arm_jitter_suppression_pipeline.png`<br>`robotic_arm_fsm_pick_and_place_timeline.png` |
| **4** | **Labs — 7-Segment** | [`labs/4_digit_seven_segment_collection/DIAGRAMS.md`](labs/4_digit_seven_segment_collection/DIAGRAMS.md) | `mech_design_lab_4_digit-seven-segment_1.ino` (`_fixed`), `_2.ino`, `_3.ino`, `mech_design_lab_4_pt2.ino`, `shift_register_7segment.ino` | `seven_segment_multiplexing_and_74hc595.png` |
| **5** | **Labs — Optical Display** | [`labs/led_display_final_working/DIAGRAMS.md`](labs/led_display_final_working/DIAGRAMS.md)<br>*(Also in `led_display_finalproject/` & `incomplete_turn_and_LED/`)* | `led_display_final_working.ino`, `led_display_finalproject.ino`, `incomplete_turn_and_LED.ino` (3D RGB Euclidean classifier + `74HC595` glyph display) | `seven_segment_multiplexing_and_74hc595.png` |
| **6** | **Labs — PWM & LEDs** | [`labs/LED/DIAGRAMS.md`](labs/LED/DIAGRAMS.md) | `LED.ino`, `LED (1).ino`, `PWM_LED_Control.ino`, `PWM_LED_Pulse.ino`, `PWM_LED_RedBlue_Pulse.ino`, `PWM_LED_Voltage_Control.ino` | `pwm_led_waveforms_and_voltage_control.png` |
| **7** | **Labs — Linear & Sonar** | [`labs/linear_distance_display/DIAGRAMS.md`](labs/linear_distance_display/DIAGRAMS.md) | `linear_distance_display.ino` ($r=50\text{ mm}$, $0\text{–}628\text{ mm}$), `ultrasonic_distance_triggers.ino` (`WIRING.md`), `ultrasonic_servo_led.ino` | `ultrasonic_distance_zones_and_timing.png` |
| **8** | **Labs — Bidirectional** | [`labs/motor_bidirectional/DIAGRAMS.md`](labs/motor_bidirectional/DIAGRAMS.md) | `motor_bidirectional.ino`, `motor_script_fixed.ino`, `stepper_360_each_way.ino`, `stepper_3_revs_each_way.ino` | `motor_and_stepper_control_profiles.png` |
| **9** | **Labs — Lab 4 Motor** | [`labs/mech_lab_4_motor_rotation/DIAGRAMS.md`](labs/mech_lab_4_motor_rotation/DIAGRAMS.md) | `mech_lab_4_motor_rotation.ino` (4-phase wave drive on `D9–D12`, `2048 steps/rev`, `stop_turn = 3`, `9600 baud` revolution telemetry) | `motor_and_stepper_control_profiles.png` |
| **10** | **Labs — Lab 1** | [`labs/mech_lab_final/DIAGRAMS.md`](labs/mech_lab_final/DIAGRAMS.md) | `mech_lab_final.ino`, `mech_lab_1_finished.ino`, `mech_lab_1_.ino`, `mech_lab_alternative.ino`, `mech-design-lab-fail.ino` | `core_labs_1_to_3_progression_and_signals.png` |
| **11** | **Labs — Lab 2** | [`labs/mech_design_lab_2_pt2_final/DIAGRAMS.md`](labs/mech_design_lab_2_pt2_final/DIAGRAMS.md) | `mech_design_lab_2_pt2_final.ino`, `mech_design_lab_2_pt1.ino`, `mech-design-lab2-pt2.ino`, `mech-design-lab2-pt3.ino`, `incomplete` variants | `core_labs_1_to_3_progression_and_signals.png` |
| **12** | **Labs — Lab 3** | [`labs/mech_design_lab_3/DIAGRAMS.md`](labs/mech_design_lab_3/DIAGRAMS.md) | `mech_design_lab_3.ino` (8-step half-step lookup table) vs. `mech_design_lab_3_forloop.ino` (4-step modulo wave drive) | `core_labs_1_to_3_progression_and_signals.png` |
| **13** | **Labs — KYLEauto** | [`labs/KYLEauto/DIAGRAMS.md`](labs/KYLEauto/DIAGRAMS.md)<br>*(Also in `labs/KYLEauto_root/DIAGRAMS.md`)* | `labs/KYLEauto/KYLEauto.ino` & `labs/KYLEauto_root/KYLEauto.ino` (4-DOF ultrasonic scan-and-retrieve arm, `544–2400 µs` waist sweep) | `kyleauto_architecture_and_timeline.png` |
