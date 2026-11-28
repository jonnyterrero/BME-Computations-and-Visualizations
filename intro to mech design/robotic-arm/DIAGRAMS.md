# 4-DOF Robotic Arm — Architecture, Signal Processing, FSM & Inverse Kinematics Diagrams

This document provides the complete technical and visual architecture for the `robotic-arm/` subsystem across its four developmental generations:
1. **Generation 1 — Direct Open-Loop Manual Control**: Unfiltered potentiometer & joystick position mapping (`01_joystick_fixed`, `02_joystick_simple`, `04_potentiometer_basic`, `4_axis_incomplete`).
2. **Generation 2 — Filtered & Rate-Limited Manual Control**: ADC multiplexer settling (`stableRead`), Exponential Moving Average (EMA) low-pass filtering, centered deadband / hysteresis, and slew-rate limiting (`Robotic_arm_no_jitters`, `03_joystick_beginner`, `05_polished_potentiometer`, `06_complete_arm`, `4_axis_4_servo_robot_arm_complete`).
3. **Generation 3 — Ultrasonic-Guided Autonomous Pick-and-Place FSM**: Non-blocking joint stepping, HC-SR04 median-of-$N$ + EWMA filtering, streak/dwell object discrimination, torque-holding grip logic, and fault/halt recovery (`Working_robotic_arm`, `v3_pick_and_place`, `robotic_arm_fsm_complete_v1`, `robotic_arm_fsm_complete_v2`, `tuned_robotic_arm`, `shorter_fsm_code`, `minimal_fsm`).
4. **Generation 4 — Analytical 3D/Polar Inverse Kinematics (`arm_kinematics.h`)**: Closed-form 2-link planar Law of Cosines + base rotation decomposition, wrist-point approach-angle solver ($\phi$), forward kinematics plug-back verification, and geometric-to-servo calibration mapping (`v4_ik_pick_and_place`, `ik_validation_test`, `ik_servo_calibration`).

---

## High-Resolution Engineering Plots

| Diagram | Preview |
| :--- | :--- |
| **1. 4-DOF IK Geometry & Reachable Workspace Envelope**<br>(`../visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png`) | ![IK Geometry and Workspace](../visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png) |
| **2. Anti-Jitter Signal Processing & Slew-Rate Pipeline**<br>(`../visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png`) | ![Jitter Suppression Pipeline](../visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png) |
| **3. Autonomous Pick-and-Place FSM Multi-Servo Timeline**<br>(`../visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png`) | ![FSM Pick and Place Timeline](../visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png) |

---

## 1. Codebase Evolution & Taxonomy

The diagram below traces the progression of all sketches in `robotic-arm/`, highlighting the hardware pin migrations (specifically the **Pin 9 $\rightarrow$ Pin 3 Timer1/Timer2 PWM conflict fix**), filtering upgrades, and control paradigms.

```mermaid
flowchart TD
    subgraph GEN1["Generation 1: Direct Open-Loop Mapping"]
        P04["04_potentiometer_basic.ino<br/>Pots: A0-A3 → Servos: D6, D5, D9, D3<br/>Direct map(0..1023, 0..180), 5 Hz (200ms)"]
        J01["01_joystick_fixed.ino & 4_axis_incomplete.ino<br/>Joysticks: A0,A2,A4,A5 → Servos: D7, D9, D11, D5<br/>Direct positional map(), DEBUG_JOYSTICKS flag"]
        J02["02_joystick_simple.ino<br/>Joysticks: A0,A2,A4,A5 → Servos: D4, D7, D10, D12<br/>Unfiltered 50 Hz loop"]
    end

    subgraph GEN2["Generation 2: Deadband, EMA Filtering & Timer Conflict Resolution"]
        J03["03_joystick_beginner.ino<br/>Positional Deadzone: ADC [450..574] → 90° center"]
        J06["06_complete_arm.ino & robotic_arm_final.ino<br/>Velocity Deadband: ADC [340..680] hold<br/>Incremental step: ±3°/tick @ 50 Hz (150°/s max)"]
        P05["05_polished_potentiometer.ino<br/>EMA Filter (α = 0.08) + Deadband (2°)<br/>Slew Limiter (≤ 2°/20ms) + Blocking Homing (12ms/°)"]
        NJ["Robotic_arm_no_jitters.ino<br/>★ Timer1 Fix: 2nd Servo D9 → D3 (Timer2)<br/>ADC Mux Dummy Read (stableRead)<br/>EMA Filter (α = 0.30) + Deadzone [340..680]"]
    end

    subgraph GEN3["Generation 3: Autonomous Ultrasonic Pick-and-Place FSM"]
        MF["minimal_fsm.ino & Automatedpickupcodev3.ino<br/>Blocking softMove() sequences + writeMicroseconds(544..2400)<br/>HC-SR04 threshold trigger (3–7 cm)"]
        SF["shorter_fsm_code.ino<br/>8-State FSM + EWMA (α = 0.40)<br/>Emergency Hand Stop (< 8 cm → STOP_HAND)"]
        WRA["Working_robotic_arm.ino<br/>Pins: D4, D7, D10, D12 | HC-SR04: D2/D3<br/>8-State FSM + Angular Streak Filter (3..6 steps @ 1°)<br/>Spread validation (Δ ≤ 0.5 cm over 2 samples)"]
        FSM2["robotic_arm_fsm_complete_v1 & v2.ino<br/>9-State Non-Blocking FSM (ST_SCAN..ST_HALT)<br/>Median-of-3 + EWMA (α = 0.35), 25ms ping spacing<br/>Transient Hand (<800ms → ST_HALT) vs Ball (≥800ms → ST_APPROACH)"]
        V3["tuned_robotic_arm.ino & v3_pick_and_place.ino<br/>Auto-detach Joint struct (prevents thermal stall)<br/>holdAttached torque lock during CLOSE_GRIP..DROP"]
    end

    subgraph GEN4["Generation 4: Analytical 3D/Polar Inverse Kinematics"]
        CAL["ik_servo_calibration.ino & calibration_for_robotic_arm_v2.ino<br/>Interactive Serial calibration (+5°/-5°)<br/>Derives OFFSET_DEG (105°) & DIR (-1.0)"]
        IKH["arm_kinematics.h & ik_math_derivation.md<br/>L1 = 100mm, L2_eff = 80mm, z0 = 50mm<br/>Case A: Fixed Approach φ | Case B: Law of Cosines<br/>Workspace Annulus: D_min = 22mm, D_max = 171mm"]
        IKV["ik_validation_test.ino<br/>12 Static Test Vectors + Dry-Run FSM<br/>Plug-back Forward Kinematics verification (< 2mm error)"]
        V4["v4_ik_pick_and_place.ino<br/>10-State Polar IK FSM + FK Scan-to-Detect Mapping<br/>Runtime useIK flag with automatic v3 fallback"]
    end

    P04 --> P05
    J01 --> J03
    J02 --> J06
    J03 --> J06
    J06 --> NJ
    P05 --> NJ
    NJ --> MF
    MF --> SF
    SF --> WRA
    SF --> FSM2
    FSM2 --> V3
    V3 --> CAL
    CAL --> IKH
    IKH --> IKV
    IKH --> V4
    V3 --> V4
```

---

## 2. Manual Control & Anti-Jitter Signal Processing Pipeline

In `Robotic_arm_no_jitters.ino` and `05_polished_potentiometer.ino`, raw 10-bit ADC readings (`0..1023`) pass through a multi-stage conditioning pipeline to eliminate three distinct hardware failure modes on the ATmega328P:
1. **ADC Multiplexer Capacitive Crosstalk**: Switching quickly between `A1`, `A2`, `A3`, and `A4` leaves residual charge on the sample-and-hold capacitor. `stableRead(pin)` executes a throwaway `analogRead(pin)` to settle the mux before capturing the real sample.
2. **High-Frequency Potentiometer/Joystick Wiper Noise**: Suppressed via a first-order Exponential Moving Average (EMA) low-pass filter:
   $$y[k] = \alpha \cdot x[k] + (1 - \alpha) \cdot y[k-1]$$
   where $\alpha = 0.30$ ($f_c \approx 2.8\text{ Hz}$ at $50\text{ Hz}$ sample rate) in `Robotic_arm_no_jitters.ino` and $\alpha = 0.08$ ($f_c \approx 0.66\text{ Hz}$) in `05_polished_potentiometer.ino`.
3. **Timer1 PWM Dropout on Pin 9**: On Arduino Uno, the `Servo` library hijacks 16-bit `Timer1`, disabling hardware PWM on `D9` and `D10` or causing severe twitching when 4 servos are driven simultaneously. Moving the 2nd servo from `D9` to `D3` (`Timer2`) eliminates timer contention.

```mermaid
flowchart LR
    subgraph HW["1. Analog Input & ADC Mux Settling"]
        ADC_MUX["ATmega328P ADC Mux<br/>Channels A0..A5"]
        DUMMY["Dummy Read:<br/>analogRead(pin)<br/>(Settles S&H Capacitor)"]
        REAL["Clean Sample x[k]:<br/>analogRead(pin) ∈ [0, 1023]"]
        ADC_MUX --> DUMMY --> REAL
    end

    subgraph FILT["2. Digital Low-Pass Filtering (EMA)"]
        EMA["Exponential Moving Average<br/>y[k] = α·x[k] + (1 - α)·y[k-1]<br/>• Joystick No-Jitter: α = 0.30<br/>• Polished Potentiometer: α = 0.08"]
        REAL --> EMA
    end

    subgraph MODE["3. Control Law & Deadband Logic"]
        direction TB
        subgraph VEL["Path A: Joystick Velocity Mode (Robotic_arm_no_jitters / 06_complete_arm)"]
            DB_V{"Deadzone Check<br/>y[k] ∈ [340, 680]?"}
            NEG["y[k] < 340:<br/>θ[k] = θ[k-1] - 3°"]
            HOLD_V["340 ≤ y[k] ≤ 680:<br/>θ[k] = θ[k-1] (Hold)"]
            POS["y[k] > 680:<br/>θ[k] = θ[k-1] + 3°"]
            DB_V -->|Below 340| NEG
            DB_V -->|In Band| HOLD_V
            DB_V -->|Above 680| POS
        end

        subgraph POS_M["Path B: Potentiometer Position + Slew Mode (05_polished_potentiometer)"]
            MAP["Linear Map:<br/>θ_target = map(y[k], 0, 1023, θ_min, θ_max)"]
            ERR["Error Computation:<br/>e = θ_target - θ_cur"]
            DB_P{"Deadband Check<br/>|e| < 2°?"}
            SLEW["Slew Rate Limiter:<br/>Δθ = constrain(e, -2°, +2°)<br/>θ[k] = θ_cur + Δθ"]
            HOLD_P["Hold θ_cur"]
            MAP --> ERR --> DB_P
            DB_P -->|Yes| HOLD_P
            DB_P -->|No| SLEW
        end
    end

    subgraph ACT["4. Joint Saturation & Servo Actuation (50 Hz)"]
        CLAMP["Soft Joint Limits:<br/>constrain(θ[k], θ_min, θ_max)<br/>• Base/Roll: [0°, 180°]<br/>• Shoulder/Elbow: [15°, 165°]<br/>• Gripper/Hand: [10°, 90°]"]
        PWM["Hardware PWM Output:<br/>Servo.write(θ) or<br/>writeMicroseconds(544..2400)<br/>Pins: D7, D3 (Timer2), D11, D5"]
    end

    EMA --> DB_V
    EMA --> MAP
    NEG & HOLD_V & POS --> CLAMP
    SLEW & HOLD_P --> CLAMP
    CLAMP --> PWM
```

---

## 3. Analytical 3D/Polar Inverse Kinematics Solver Pipeline

In `arm_kinematics.h` and `v4_ik_pick_and_place.ino`, the 4-DOF arm is decoupled into:
- **Base Yaw ($\theta_{\text{elbow}}$)**: Revolute sweep on Pin 5 ($0^\circ \dots 180^\circ$).
- **2-Link Planar Manipulator ($q_1, q_2$)**: Operating in the vertical radial plane $(r, z')$ where $z' = z - z_0$, with forearm link $L_1 = 100.0\text{ mm}$, effective wrist+gripper link $L_{\text{eff}} = 80.0\text{ mm}$, and shoulder pivot height $z_0 = 50.0\text{ mm}$.

```mermaid
flowchart TD
    IN["Input Target:<br/>Cartesian (x, y, z) or PolarTarget (r, θ, z, φ)<br/>where r = √(x² + y²), θ = atan2(y, x)"]
    
    subgraph BOUND["Step 1: Cylindrical Projection & Workspace Guard"]
        PROJ["Vertical Plane Projection:<br/>z' = z - z₀  (z₀ = 50.0 mm)<br/>D = √(r² + z'²)"]
        WS_CHK{"Workspace Bounds Valid?<br/>r ≥ 10 mm AND z ≥ 0 mm<br/>D_min (22.0 mm) ≤ D ≤ D_max (171.0 mm)"}
        FAIL_WS["Return sol.valid = false<br/>Trigger STATE_RESET / v3 Fallback"]
    end

    subgraph BASE["Step 2: Base Rotation Mapping"]
        ELBOW_MAP["θ_elbow_servo = constrain(round(ELBOW_OFFSET + ELBOW_DIR · θ), 0, 180)<br/>(ELBOW_OFFSET = 0°, ELBOW_DIR = +1.0)"]
    end

    subgraph SOLVER["Step 3: Planar 2-Link Inverse Kinematics (L₁ = 100 mm, L_eff = 80 mm)"]
        PHI_CHK{"Approach Angle φ Specified?<br/>(φ > -998.0°)"}
        
        subgraph CASE_A["Case A: Wrist-Point Subtraction (Constrained φ = q₁ + q₂)"]
            WP["Compute Wrist Pivot (r_w, z_w):<br/>r_w = r - L_eff · cos(φ)<br/>z_w = z' - L_eff · sin(φ)<br/>D_w = √(r_w² + z_w²)"]
            DW_CHK{"|D_w - L₁| < 8.0 mm?"}
            SOL_A["q₁ = atan2(z_w, r_w)<br/>q₂ = φ - q₁<br/>φ_actual = φ"]
        end

        subgraph CASE_B["Case B: Law of Cosines (Position-Only / Candidate Search)"]
            LOC["cos(q₂) = clamp((D² - L₁² - L_eff²) / (2 · L₁ · L_eff), -1, 1)<br/>Candidates: q₂ ∈ { +acos(cos(q₂)) [Elbow-Down], -acos(cos(q₂)) [Elbow-Up] }"]
            ATAN["For each candidate q₂:<br/>α = atan2(z', r)<br/>β = atan2(L_eff · sin(q₂), L₁ + L_eff · cos(q₂))<br/>q₁ = α - β,   φ_actual = q₁ + q₂"]
            CAND_SEL["Filter out candidates violating servo limits (0°, 180°)<br/>Select candidate minimizing |φ_actual - φ_desired|"]
        end
    end

    subgraph CALIB["Step 4: Geometric-to-Servo Calibration & Actuation"]
        MAP_S["Linear Calibration Transform:<br/>s_forearm = constrain(round(105.0 - 1.0 · q₁_deg), 0, 180)<br/>s_wrist   = constrain(round(105.0 - 1.0 · q₂_deg), 0, 180)"]
        OUT["Output IKSolution { elbow_deg, forearm_deg, wrist_deg, phi_actual, valid = true }<br/>→ jointMoveTo(jElbow), jointMoveTo(jForearm), jointMoveTo(jWrist)"]
    end

    IN --> PROJ --> WS_CHK
    WS_CHK -->|No| FAIL_WS
    WS_CHK -->|Yes| ELBOW_MAP --> PHI_CHK
    PHI_CHK -->|Yes| WP --> DW_CHK
    DW_CHK -->|Yes| SOL_A --> MAP_S
    DW_CHK -->|No: Fallback to Case B| LOC
    PHI_CHK -->|No: IK_PHI_FREE| LOC
    LOC --> ATAN --> CAND_SEL
    CAND_SEL -->|Valid Candidate Found| MAP_S
    CAND_SEL -->|Both Configs OOB| FAIL_WS
    MAP_S --> OUT
```

---

## 4. Autonomous Pick-and-Place Finite State Machine (`stateDiagram-v2`)

The state diagram below synthesizes the autonomous pick-and-place FSM across `robotic_arm_fsm_complete_v2.ino`, `v3_pick_and_place.ino`, `Working_robotic_arm.ino`, and `v4_ik_pick_and_place.ino`, showing both the **nominal object retrieval cycle** and the **safety/fault recovery branches** (`ST_HALT` transient hand rejection and timeout recovery).

```mermaid
stateDiagram-v2
    direction TB

    [*] --> STATE_RESET : Power-On / setup()

    state "STATE_SCAN / ST_SCAN" as SCAN {
        [*] --> SweepEndpoints
        SweepEndpoints : Sweep Base/Elbow 0° ↔ 135°
        SweepEndpoints : Wrist horizontal (90°), Forearm retracted (45°)
        SweepEndpoints : HC-SR04 Median-of-3 + EWMA (α = 0.30..0.35)
    }

    state "STATE_DWELL / ST_DETECTED" as DWELL {
        [*] --> ConfirmObject
        ConfirmObject : Pause at scan angle & sample HC-SR04
        ConfirmObject : Check range d ∈ [2.0 cm, 15.0 cm]
        ConfirmObject : Require 3 consecutive hits / 800 ms persistence
        ConfirmObject : v4 IK: Compute r_det = r_tip + d, θ_det = θ_elbow
    }

    state "ST_HALT / STOP_HAND" as HALT {
        [*] --> SafePause
        SafePause : Transient object (< 800 ms) or Hand too close (< 8 cm)
        SafePause : Open Gripper (0°) + Raise Wrist (150°/40°)
        SafePause : Hold safe pose for HALT_PAUSE_MS (2000 ms)
    }

    state "STATE_APPROACH + OPEN_GRIP" as APPROACH {
        [*] --> MoveAboveTarget
        MoveAboveTarget : Lock Elbow at θ_det, Open Hand (0°)
        MoveAboveTarget : v4 IK: Solve (r_det, θ_det, z_det + 30mm, φ = -90°)
        MoveAboveTarget : Wait SETTLE_MS (300..500 ms)
    }

    state "STATE_LOWER_WRIST / ST_GRAB (Phase 0)" as LOWER {
        [*] --> ReachToObject
        ReachToObject : v3/v2: Wrist → WRIST_DOWN (170°/60°), Forearm → 105°
        ReachToObject : v4 IK: Solve (r_det, θ_det, z = 0mm, φ = -90°)
        ReachToObject : Working_robotic_arm: UpperArm → 45°, Forearm → 98°
    }

    state "STATE_CLOSE_GRIP / ST_GRAB (Phase 1-2)" as GRAB {
        [*] --> ClampTarget
        ClampTarget : Hand → HAND_CLOSED (90°..115°)
        ClampTarget : Call jointHold(jHand) — keep PWM active for torque!
        ClampTarget : Wait GRIP_CLOSE_MS / SETTLE_MS (300..500 ms)
    }

    state "STATE_LIFT / ST_LIFT" as LIFT {
        [*] --> ElevatePayload
        ElevatePayload : Maintain jointHold(jHand) torque lock
        ElevatePayload : v3/v2: Wrist → WRIST_UP (40°/150°), Forearm → 45°
        ElevatePayload : v4 IK: Solve (r_det, θ_det, z_det + 60mm, φ = FREE)
    }

    state "STATE_TRANSFER / ST_MOVE_DROP" as TRANSFER {
        [*] --> SwingToCup
        SwingToCup : Phase 0: Sweep Elbow → DROP_POS (170°..180°)
        SwingToCup : Phase 1: Tilt Wrist → WRIST_DROP (130°/90°)
        SwingToCup : v4 IK: Solve (r=80mm, θ=170°, z=100mm, φ=-45°)
    }

    state "STATE_DROP / ST_RELEASE" as DROP {
        [*] --> ReleasePayload
        ReleasePayload : Call jointRelease(jHand)
        ReleasePayload : Open Hand → HAND_OPEN (0° / 170°)
        ReleasePayload : Wait DROP_HOLD_MS / SETTLE_MS (300..500 ms)
    }

    state "STATE_RESET / ST_RETURN" as STATE_RESET {
        [*] --> ReturnHome
        ReturnHome : Clear pickup cache & sensor EWMA buffer
        ReturnHome : Return Wrist → Scan/Up, Forearm → 45°, Elbow → 0°
        ReturnHome : v4 IK: Move to Home (r=70mm, θ=0°, z=90mm, φ=0°)
    }

    SCAN --> DWELL : Endpoint reached or streak candidate
    DWELL --> SCAN : Dwell timeout (2000 ms) / No object
    DWELL --> HALT : Object vanishes < 800 ms (Transient Hand)
    HALT --> SCAN : HALT_PAUSE_MS (2000 ms) elapsed
    DWELL --> APPROACH : Object confirmed (3 pings & ≥ 800 ms)
    APPROACH --> LOWER : Joints settled
    LOWER --> GRAB : Wrist & Forearm arrived at ball
    GRAB --> LIFT : Gripper closed & settled
    LIFT --> TRANSFER : Payload elevated clear of table
    TRANSFER --> DROP : Arrived at drop zone (θ = 170°..180°)
    DROP --> STATE_RESET : Payload released
    STATE_RESET --> SCAN : All joints homed & settled

    APPROACH --> STATE_RESET : Timeout (> 12 s) or IK Fail
    LOWER --> STATE_RESET : Timeout (> 12 s) or IK Fail
    LIFT --> STATE_RESET : Carry Timeout (> 5..20 s)
    TRANSFER --> STATE_RESET : Carry Timeout (> 5..20 s)
```

---

## 5. Comprehensive Parameter & Pinout Reference Tables

### 5.1 Kinematic & Calibration Constants (`arm_kinematics.h` & `v4_ik_pick_and_place.ino`)

| Parameter Macro | Value | Units | Physical Meaning |
| :--- | :---: | :---: | :--- |
| `ARM_L1_MM` | `100.0` | mm | Forearm pivot to wrist pivot link length ($L_1$) |
| `ARM_L2_EFF_MM` | `80.0` | mm | Wrist pivot to fingertip effective length ($L_{\text{eff}} = L_2 + L_3$) |
| `ARM_BASE_Z_MM` | `50.0` | mm | Height of forearm pivot above table surface ($z_0$) |
| `WS_OUTER_MARGIN` | `0.95` | ratio | Outer singularity safety factor ($D_{\max} = 0.95 \times 180 = 171.0\text{ mm}$) |
| `WS_INNER_MARGIN` | `1.10` | ratio | Inner retraction safety factor ($D_{\min} = 1.10 \times 20 = 22.0\text{ mm}$) |
| `WS_R_MIN_MM` | `10.0` | mm | Overhead singularity minimum radial reach ($r_{\min}$) |
| `WS_Z_MIN_MM` | `0.0` | mm | Table surface floor constraint ($z_{\min}$) |
| `ELBOW_OFFSET_DEG` / `DIR` | `0.0` / `+1.0` | deg | Base rotation calibration: $\theta_{\text{servo}} = 0^\circ + 1.0 \cdot \theta_{\text{geo}}$ |
| `FOREARM_OFFSET_DEG` / `DIR` | `105.0` / `-1.0` | deg | Forearm calibration: $\theta_{\text{servo}} = 105^\circ - 1.0 \cdot q_1$ ($0^\circ$ geo = horizontal) |
| `WRIST_OFFSET_DEG` / `DIR` | `105.0` / `-1.0` | deg | Wrist calibration: $\theta_{\text{servo}} = 105^\circ - 1.0 \cdot q_2$ ($0^\circ$ geo = collinear) |

### 5.2 Polar & Joint-Space Waypoints Across Key Sketches

| Waypoint / State | `v4_ik_pick_and_place` Polar $(r, \theta, z, \phi)$ | `v4` Solved Servo $(E, F, W, H)$ | `v3_pick_and_place` $(E, F, W, H)$ | `robotic_arm_fsm_complete_v2` $(E, F, W, H)$ | `Working_robotic_arm` $(S, U, F, C)$ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Home / Reset** | $(70\text{ mm}, 0^\circ, 90\text{ mm}, 0^\circ)$ | $(0^\circ, 29^\circ, 173^\circ, 0^\circ)$ | $(0^\circ, 45^\circ, 90^\circ, 0^\circ)$ | $(0^\circ, 45^\circ, 150^\circ, 0^\circ)$ | $(0^\circ, 80^\circ, 55^\circ, 170^\circ)$ |
| **Scan Sweep** | $(180\text{ mm}, 0^\circ\!\leftrightarrow\!135^\circ, 50\text{ mm}, \text{FREE})$ | $(0^\circ\!\leftrightarrow\!135^\circ, 105^\circ, 105^\circ, 0^\circ)$ | $(0^\circ\!\leftrightarrow\!135^\circ, 45^\circ, 90^\circ, 0^\circ)$ | $(0^\circ\!\leftrightarrow\!135^\circ, 45^\circ, 150^\circ, 0^\circ)$ | $(0^\circ\!\leftrightarrow\!135^\circ, 80^\circ, 55^\circ, 170^\circ)$ |
| **Approach** | $(r_{\text{det}}, \theta_{\text{det}}, 30\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 107^\circ, 169^\circ, 0^\circ)$* | $(\theta_{\text{det}}, 45^\circ, 90^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 150^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 80^\circ, 55^\circ, 170^\circ)$ |
| **Pickup / Lower** | $(r_{\text{det}}, \theta_{\text{det}}, 0\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 126^\circ, 159^\circ, 0^\circ)$* | $(\theta_{\text{det}}, 45^\circ, 170^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 105^\circ, 60^\circ, 0^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 98^\circ, 170^\circ)$ |
| **Close Grip** | Hold $(r_{\text{det}}, \theta_{\text{det}}, 0\text{ mm}, -90^\circ)$ | $(\theta_{\text{det}}, 126^\circ, 159^\circ, 110^\circ)$* | $(\theta_{\text{det}}, 45^\circ, 170^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 105^\circ, 60^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 98^\circ, 115^\circ)$ |
| **Lift / Carry** | $(r_{\text{det}}, \theta_{\text{det}}, 30..60\text{ mm}, \text{FREE})$ | $(\theta_{\text{det}}, 107^\circ, 169^\circ, 110^\circ)$* | $(\theta_{\text{det}}, 45^\circ, 40^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 45^\circ, 150^\circ, 90^\circ)$ | $(\theta_{\text{det}}, 170^\circ, 170^\circ, 115^\circ)$ |
| **Transfer / Drop** | $(80\text{ mm}, 170^\circ, 100\text{ mm}, -45^\circ)$ | $(170^\circ, 29^\circ, 172^\circ, 0^\circ)$ | $(180^\circ, 45^\circ, 130^\circ, 0^\circ)$ | $(180^\circ, 45^\circ, 90^\circ, 0^\circ)$ | $(180^\circ, 170^\circ, 170^\circ, 170^\circ)$ |

*\*Note: `v4` Approach/Pickup/Lift angles shown for a typical detected ball at $r_{\text{det}} = 135\text{ mm}, \theta_{\text{det}} = 60^\circ, z_{\text{det}} = 0\text{ mm}$ solved via Elbow-Up Law of Cosines.*

### 5.3 Hardware Pin Mapping Matrix Across Versions

| Sketch / Version | Base / Elbow | Shoulder / Forearm | Elbow / Wrist | Gripper / Hand | Sensor / Analog Inputs |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `01_joystick_fixed` | `D5` (4th) | `D11` (Hand/3rd) | `D9` (2nd) | `D7` (Top) | Joysticks: `A0, A2, A4, A5` |
| `02_joystick_simple` | `D4` (S1) | `D7` (S2) | `D10` (S3) | `D12` (S4) | Joysticks: `A0, A2, A4, A5` |
| `03_joystick_beginner` | `D6` (Roll) | `D5` (X) | `D9` (Y) | `D3` (Mouth) | Joysticks: `A0, A1, A2, A3` |
| `04_potentiometer_basic` | `D6` (Roll) | `D5` (X) | `D9` (Y) | `D3` (Mouth) | Pots: `A0, A1, A2, A3` |
| `05_polished_potentiometer` | `D6` (Roll) | `D5` (X) | `D9` (Y) | `D3` (Mouth) | Pots: `A0, A1, A2, A3` |
| `06_complete_arm` | `D5` (Elbow) | `D11` (Forearm) | `D9` (Wrist) | `D7` (Hand) | Joysticks: `A4, A1, A5, A3` |
| `Robotic_arm_no_jitters` | `D5` (4th) | `D11` (Hand) | **`D3` (Timer2 Fix)** | `D7` (Top) | Joysticks: `A4, A1, A2, A3` |
| `Working_robotic_arm` | `D12` (Shoulder) | `D10` (UpperArm) | `D7` (Forearm) | `D4` (Wrist/Claw) | HC-SR04: `TRIG=D2, ECHO=D3` |
| `v3_pick_and_place` / `v2` / `v4_ik` | `D5` (Elbow) | `D11` (Forearm) | `D3` (Wrist) | `D7` (Hand) | HC-SR04: `TRIG=D2, ECHO=D4` |
