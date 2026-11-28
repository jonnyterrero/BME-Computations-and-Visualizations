# Mechatronics Laboratory Modules (`labs/`) — Architecture, Waveforms & Subfolder Index

> **Live Interactive Simulator**: [Open Mechatronics Labs Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

This directory contains all **13 laboratory modules** (28 Arduino sketches) covering digital I/O, `INPUT_PULLUP` edge-triggered state machines, 10-bit SAR ADC voltage comparators (`ADC = 819` / `4.00 V`), hardware PWM duty-cycle control, `74HC595` shift registers, 4-digit 7-segment time-division multiplexing (TDM), 3D RGB optical reflectance classification, `HC-SR04` ultrasonic time-of-flight triggers, `28BYJ-48` / `ULN2003` stepper motors, and the `KYLEauto` autonomous 4-DOF arm.

---

## Complete Index of All 13 Lab Folders

| # | Lab Subfolder | Primary Sketch(es) | Hardware & Control Focus | Visual Diagram |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **[`mech_lab_final/`](./mech_lab_final/)** | `mech_lab_final.ino`, `mech_lab_1_.ino`, `mech_lab_1_finished.ino` | **Lab 1**: `INPUT_PULLUP` falling-edge button FSM + `4.00 V` (`ADC = 819`) comparator & `250 ms` alternating Red/Blue PWM flasher | [`core_labs_1_to_3_progression_and_signals.png`](../visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png) |
| **2** | **[`mech_design_lab_2_pt2_final/`](./mech_design_lab_2_pt2_final/)** | `mech_design_lab_2_pt2_final.ino`, `mech_design_lab_2_pt1.ino` | **Lab 2**: Hybrid PWM dimmer + `HC-SR04` 4-zone ultrasonic controller; fixed `Servo::write(0,180)` bug with incremental `<10 cm` sweep | [`core_labs_1_to_3_progression_and_signals.png`](../visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png) |
| **3** | **[`mech_design_lab_3/`](./mech_design_lab_3/)** | `mech_design_lab_3.ino`, `mech_design_lab_3_forloop.ino` | **Lab 3**: `28BYJ-48` 8-phase half-step lookup table (`STEP_SEQ[8][4]`) vs. compact 4-phase modulo `for`-loop wave drive | [`core_labs_1_to_3_progression_and_signals.png`](../visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png) |
| **4** | **[`mech_lab_4_motor_rotation/`](./mech_lab_4_motor_rotation/)** | `mech_lab_4_motor_rotation.ino` | **Lab 4A**: 4-phase wave drive (`D9–D12`, `2048 steps/rev`), revolution counter (`stop_turn = 3`), `2000 ms` dwell reversal | [`motor_and_stepper_control_profiles.png`](../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png) |
| **5** | **[`4_digit_seven_segment_collection/`](./4_digit_seven_segment_collection/)** | `mech_design_lab_4_digit_seven_segment_3.ino`, `shift_register_7segment.ino` | **Lab 4B**: `74HC595` 3-wire shift register (`D2–D4`) + 4-digit TDM (`D5–D8`) + non-blocking stepper distance readout (`0000–0628 mm`) | [`seven_segment_multiplexing_and_74hc595.png`](../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png) |
| **6** | **[`LED/`](./LED/)** | `PWM_LED_Voltage_Control.ino`, `PWM_LED_Pulse.ino`, `PWM_LED_RedBlue_Pulse.ino`, `LED.ino` | 4-channel hardware PWM (`D3, D5, D6, D9`), `4.00 V` (`PWM = 204`) triangular breathing ramp, `ADC = 819` comparator | [`pwm_led_waveforms_and_voltage_control.png`](../visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png) |
| **7** | **[`led_display_final_working/`](./led_display_final_working/)** | `led_display_final_working.ino` | Active RGB strobe (`G=D8, R=D7, B=D12`), `A3` photoresistor, 3D Euclidean nearest-neighbor classifier, `74HC595` glyph display (`y,g,r,b,-`) | [`seven_segment_multiplexing_and_74hc595.png`](../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png) |
| **8** | **[`led_display_finalproject/`](./led_display_finalproject/)** | `led_display_finalproject.ino` | Sequential 1-second RGB illumination test cycle (`Red=D2, Blue=D3, Green=D4, Common=A0`) | [`seven_segment_multiplexing_and_74hc595.png`](../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png) |
| **9** | **[`incomplete_turn_and_LED/`](./incomplete_turn_and_LED/)** | `incomplete_turn_and_LED.ino` | 8-bit `74HC595` startup segment diagnostic walk (`1 << i`) + bidirectional 3-revolution stepper rotation counter (`0..3`) | [`seven_segment_multiplexing_and_74hc595.png`](../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png) |
| **10** | **[`linear_distance_display/`](./linear_distance_display/)** | `linear_distance_display.ino`, `ultrasonic_distance_triggers.ino`, `ultrasonic_servo_led.ino` | Non-blocking stepper arc-length display ($r=50\text{ mm} \to 0\text{–}628\text{ mm}$) + `HC-SR04` 4-zone ultrasonic triggers (`WIRING.md`) | [`ultrasonic_distance_zones_and_timing.png`](../visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png) |
| **11** | **[`motor_bidirectional/`](./motor_bidirectional/)** | `motor_bidirectional.ino`, `stepper_360_each_way.ino`, `stepper_3_revs_each_way.ino`, `motor_script_fixed.ino` | Bidirectional `28BYJ-48` (`±360°` and `±1080°` at `14.65 RPM`), 8-phase half-step vs. 4-phase wave drive, `2000 ms` coast dwell | [`motor_and_stepper_control_profiles.png`](../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png) |
| **12** | **[`KYLEauto/`](./KYLEauto/)** | `KYLEauto.ino` | Autonomous 4-DOF ultrasonic scan-and-retrieve arm (`D11, D7, D4, D5`, `HC-SR04` on `D2/D3`, `4..7 cm` lock window) | [`kyleauto_architecture_and_timeline.png`](../visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png) |
| **13** | **[`KYLEauto_root/`](./KYLEauto_root/)** | `KYLEauto.ino` | Hardware PWM pin migration (`D3, D5, D6, D9`), `curWr = 30°` initialization bug fix, deterministic `20.53 s` 10-stage grab/return | [`kyleauto_architecture_and_timeline.png`](../visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png) |

---

## High-Resolution Lab Engineering Figures (`180 DPI`)

### 1. 7-Segment Bitmask Table, 4-Digit TDM Strobe Timing & 74HC595 Shift Register (`visuals/labs-displays-leds/`)
![7-Segment Multiplexing and 74HC595](../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

### 2. PWM Duty-Cycle Waveforms, 4.00V (`ADC = 819`) Comparator & Triangular Breathing Ramp (`visuals/labs-displays-leds/`)
![PWM LED Waveforms and Voltage Control](../visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png)

### 3. HC-SR04 Ultrasonic Time-of-Flight Waveforms & 4-Zone Spatial Actuator Map (`visuals/labs-sensors-motors/`)
![Ultrasonic Distance Zones and Timing](../visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png)

### 4. Bidirectional Motor/Stepper Velocity, Position & 8-Phase vs. 4-Phase Coil Matrices (`visuals/labs-sensors-motors/`)
![Motor and Stepper Control Profiles](../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png)

### 5. Core Labs 1–3 Progression, Waveforms & Bug-Fix Analysis (`visuals/labs-core-kyleauto/`)
![Core Labs 1 to 3 Progression and Signals](../visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png)

### 6. `KYLEauto` Hardware PWM Migration, Ultrasonic Deadband & 20.53s Actuation Timeline (`visuals/labs-core-kyleauto/`)
![KYLEauto Architecture and Timeline](../visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png)
