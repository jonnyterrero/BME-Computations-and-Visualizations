# Bidirectional Motor & Stepper Control — Technical Diagrams

> **Live Interactive Simulator**: [Open 28BYJ-48 Stepper & H-Bridge Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

![Motor and Stepper Control Profiles](../../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png)

---

## 1. Sketch Architecture & Kinematic Comparison

The `motor_bidirectional` directory implements bidirectional motion control for the `28BYJ-48` 5V geared stepper motor driven by a `ULN2003` Darlington transistor array on Arduino pins `D9, D10, D11, D12`, alongside standard H-Bridge/transistor bidirectional state machine patterns (`Forward` $\rightarrow$ `Brake/Coast (All Coils LOW)` $\rightarrow$ `Reverse`).

| Sketch File | Excitation Mode | Step Delay & Speed | Steps / Rev | Motion Profile | Cycle Termination |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `motor_bidirectional.ino` | 8-Phase Half-Step (`STEP_SEQ[8][4]`) | `delayValue = 2 ms`<br>(`500 steps/s` $\approx 14.65\text{ RPM}$) | `2048` | `+1 rev` (`+360°`, `4.096 s`) $\rightarrow$ `2000 ms` pause $\rightarrow$ `-1 rev` (`-360°`, `4.096 s`) $\rightarrow$ `2000 ms` pause | Halts permanently after `stop_turn = 3` full bidirectional cycles (`turnCounter >= 3`). |
| `motor_script_fixed.ino` | 4-Phase Full-Step Wave Drive (1 coil active) | `delayValue = 2 ms`<br>(`500 steps/s` $\approx 14.65\text{ RPM}$) | `2048` | `+3 revs` (`+1080°`, `6144 steps`, `12.288 s`) $\rightarrow$ `2000 ms` pause $\rightarrow$ `-3 revs` (`-1080°`, `12.288 s`) $\rightarrow$ `2000 ms` pause | Continuous infinite loop; prints `turnCounter` (`1, 2, 3`) at `9600 baud`. |
| `stepper_360_each_way.ino` | 8-Phase Half-Step (`STEP_SEQ[8][4]`) | `delayValue = 2 ms`<br>(`500 steps/s` $\approx 14.65\text{ RPM}$) | `2048` | `+1 rev` (`+360°`, `2048 steps`, `4.096 s`) $\rightarrow$ `2000 ms` pause $\rightarrow$ `-1 rev` (`-360°`, `4.096 s`) $\rightarrow$ `2000 ms` pause | Continuous infinite loop (`runSteps(2048, ±1)`). |
| `stepper_3_revs_each_way.ino` | 8-Phase Half-Step (`STEP_SEQ[8][4]`) | `delayValue = 2 ms`<br>(`500 steps/s` $\approx 14.65\text{ RPM}$) | `2048` | `+3 revs` (`3 × 360° = +1080°`, `12.288 s`) $\rightarrow$ `2000 ms` pause $\rightarrow$ `-3 revs` (`-1080°`, `12.288 s`) $\rightarrow$ `2000 ms` pause | Continuous infinite loop (`for rev = 0..2: runOneRevolution(±1)`). |

---

## 2. Bidirectional Motor Driver & H-Bridge / ULN2003 State Machine

Whether driving a DC motor through a dual H-Bridge (`L298N` / `L293D` with `IN1`, `IN2`, `ENA`) or commutation phases on a `ULN2003` 4-channel driver (`IN1–IN4` on `D9–D12`), every bidirectional reversal in this module enforces a mandatory `2000 ms` zero-current dwell state (`allPinsLow()`) between direction changes to prevent back-EMF current spikes and mechanical gear shock.

```mermaid
stateDiagram-v2
    [*] --> Init : setup() Configures D9–D12 OUTPUT

    state "Forward Drive (CW / dir = +1)" as Forward {
        [*] --> StepCW
        StepCW : Step Index Increment
        StepCW : Half-Step: stepPhase = (stepPhase + 1) % 8
        StepCW : Wave-Drive: phase = stepCounter % 4
        StepCW : H-Bridge Equivalent: IN1=HIGH, IN2=LOW, ENA=PWM
        StepCW --> CheckTargetCW : delay(2 ms)
        CheckTargetCW --> StepCW : stepCounter < Target (2048 or 6144)
        CheckTargetCW --> [*] : Target Reached (360° or 1080°)
    }

    state "Forward-to-Reverse Coast / Dwell" as Pause1 {
        [*] --> DeEnergize1
        DeEnergize1 : allPinsLow() -> D9=0, D10=0, D11=0, D12=0
        DeEnergize1 : H-Bridge Equivalent: ENA=LOW (Coast) or IN1=IN2 (Brake)
        DeEnergize1 : Rotor Decelerates & Holds Zero Torque for PAUSE_MS = 2000 ms
    }

    state "Reverse Drive (CCW / dir = -1)" as Reverse {
        [*] --> StepCCW
        StepCCW : Step Index Decrement
        StepCCW : Half-Step: stepPhase = (stepPhase - 1 + 8) % 8
        StepCCW : Wave-Drive: phase = (3 - (stepCounter % 4)) % 4
        StepCCW : H-Bridge Equivalent: IN1=LOW, IN2=HIGH, ENA=PWM
        StepCCW --> CheckTargetCCW : delay(2 ms)
        CheckTargetCCW --> StepCCW : stepCounter < Target (2048 or 6144)
        CheckTargetCCW --> [*] : Target Reached (-360° or -1080°)
    }

    state "Reverse-to-Forward Coast / Dwell" as Pause2 {
        [*] --> DeEnergize2
        DeEnergize2 : allPinsLow() -> D9=0, D10=0, D11=0, D12=0
        DeEnergize2 : Dwell for PAUSE_MS = 2000 ms
        DeEnergize2 : Increment Cycle Counter (turnCounter++)
    }

    Init --> Forward
    Forward --> Pause1 : N Revolutions Complete
    Pause1 --> Reverse : 2000 ms Elapsed
    Reverse --> Pause2 : N Revolutions Complete
    Pause2 --> Forward : Repeat Forever (stepper_360 / stepper_3_revs / fixed)
    Pause2 --> Halted : motor_bidirectional.ino (turnCounter >= 3)

    state "Permanent Idle (allPinsLow)" as Halted
    Halted --> Halted : return in loop()
```

---

## 3. 360° (`stepper_360_each_way.ino`) vs. 3-Revolution (`stepper_3_revs_each_way.ino`) Control Loops

```mermaid
flowchart LR
    subgraph S360["stepper_360_each_way.ino (±360° Cycle = 12.19 s)"]
        direction TB
        A1(["loop() Start"]) --> A2["runSteps(2048, +1)<br/>2048 Half-Steps CW (+360°)<br/>Duration: 2048 × 2 ms = 4.096 s"]
        A2 --> A3["allPinsLow()<br/>D9=0, D10=0, D11=0, D12=0<br/>delay(2000 ms)"]
        A3 --> A4["runSteps(2048, -1)<br/>2048 Half-Steps CCW (-360°)<br/>Duration: 2048 × 2 ms = 4.096 s"]
        A4 --> A5["allPinsLow()<br/>D9=0, D10=0, D11=0, D12=0<br/>delay(2000 ms)"]
        A5 --> A1
    end

    subgraph S3REV["stepper_3_revs_each_way.ino (±1080° Cycle = 28.58 s)"]
        direction TB
        B1(["loop() Start"]) --> B2["For rev = 0 to 2 (3×):<br/>runOneRevolution(+1)<br/>3 × 2048 = 6144 Half-Steps CW (+1080°)<br/>Duration: 6144 × 2 ms = 12.288 s"]
        B2 --> B3["allPinsLow()<br/>D9=0, D10=0, D11=0, D12=0<br/>delay(2000 ms)"]
        B3 --> B4["For rev = 0 to 2 (3×):<br/>runOneRevolution(-1)<br/>3 × 2048 = 6144 Half-Steps CCW (-1080°)<br/>Duration: 6144 × 2 ms = 12.288 s"]
        B4 --> B5["allPinsLow()<br/>D9=0, D10=0, D11=0, D12=0<br/>delay(2000 ms)"]
        B5 --> B1
    end
```

---

## 4. 28BYJ-48 Coil Excitation Sequences (8-Step Half-Step vs. 4-Step Wave Drive)

```mermaid
flowchart TD
    subgraph HalfStep["8-Step Half-Step Sequence (STEP_SEQ[8][4]) — Higher Torque & Smoothness"]
        direction LR
        H0["Phase 0<br/>[1, 0, 0, 0]<br/>D9 HIGH"] --> H1["Phase 1<br/>[1, 1, 0, 0]<br/>D9+D10 HIGH"]
        H1 --> H2["Phase 2<br/>[0, 1, 0, 0]<br/>D10 HIGH"]
        H2 --> H3["Phase 3<br/>[0, 1, 1, 0]<br/>D10+D11 HIGH"]
        H3 --> H4["Phase 4<br/>[0, 0, 1, 0]<br/>D11 HIGH"]
        H4 --> H5["Phase 5<br/>[0, 0, 1, 1]<br/>D11+D12 HIGH"]
        H5 --> H6["Phase 6<br/>[0, 0, 0, 1]<br/>D12 HIGH"]
        H6 --> H7["Phase 7<br/>[1, 0, 0, 1]<br/>D9+D12 HIGH"]
        H7 -. "CW (+1) Wrap" .-> H0
    end

    subgraph WaveDrive["4-Step Full-Step Wave Drive (motor_script_fixed.ino) — Single Coil Excitation"]
        direction LR
        W0["Phase 0<br/>[1, 0, 0, 0]<br/>D9 HIGH"] --> W1["Phase 1<br/>[0, 1, 0, 0]<br/>D10 HIGH"]
        W1 --> W2["Phase 2<br/>[0, 0, 1, 0]<br/>D11 HIGH"]
        W2 --> W3["Phase 3<br/>[0, 0, 0, 1]<br/>D12 HIGH"]
        W3 -. "CW (+1) Wrap" .-> W0
    end
```
