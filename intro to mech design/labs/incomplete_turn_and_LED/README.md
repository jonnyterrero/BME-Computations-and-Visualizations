# Stepper Rotation Counter & 74HC595 7-Segment Display (`incomplete_turn_and_LED`)

> **Live Interactive Simulator**: [Open 74HC595 & Stepper Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

Control flowcharts, hardware topology, 8-bit startup segment diagnostic walk, and 7-segment bitmask tables for `incomplete_turn_and_LED.ino`.

![7-Segment Multiplexing and 74HC595 Shift Register Architecture](../../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

![Motor and Stepper Control Profiles](../../visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png)

---

## 1. Sketch Inventory & Hardware Pin Mapping

| Sketch File | Illumination / Actuator Pins | Sensor / Input Pins | 74HC595 Shift Register Pins | Core Algorithm |
| :--- | :--- | :--- | :--- | :--- |
| `incomplete_turn_and_LED.ino` | `ULN2003` Stepper: `D9, D10, D11, D12`<br/>Status LED: `D13` (`HIGH`) | None | `latchPin = D2`<br/>`dataPin = D3`<br/>`clockPin = D4`<br/>(`MSBFIRST`) | 8-bit startup segment mapping walk (`1 << i`, `3000 ms`/bit), bidirectional 3-revolution stepper cycle (`2048 steps/rev`), live rotation counter (`0..3`) on 7-seg |
| `led_display_final_working.ino` | `G = D8` (Green LED)<br/>`R = D7` (Red LED)<br/>`B = D12` (Blue LED) | `S = A3` (Photoresistor / Photodetector ADC) | `LATCH_PIN = D2`<br/>`DATA_PIN = D3`<br/>`CLOCK_PIN = D4`<br/>(`LSBFIRST`) | 5-class 3D RGB reflectance calibration (`saved[5][3]`), squared Euclidean distance nearest-neighbor (`bestMatch`), 3-sample temporal stability filter (`REQUIRED_STABLE = 3`), 7-seg letter display |

---

## 2. `incomplete_turn_and_LED.ino` — Stepper Rotation Counter & 7-Segment Diagnostic Flowchart

```mermaid
flowchart TD
    Setup(["setup():<br/>Motor Pins D9..D12 OUTPUT<br/>74HC595 LATCH=D2, DATA=D3, CLOCK=D4 OUTPUT<br/>Status LED D13 = HIGH"]) --> DiagLoop["8-Bit Segment Diagnostic Walk (i = 0..7):<br/>val = (1 << i)<br/>latchPin LOW → shiftOut(MSBFIRST, val) → latchPin HIGH<br/>delay(3000) ms per segment"]

    DiagLoop --> MainLoop["loop()"]
    MainLoop --> CalcPhase["Compute Full-Step Coil Phase:<br/>phase = stepCounter % 4<br/>If direction_rotation == -1: phase = (3 - phase) % 4"]
    CalcPhase --> DriveCoils["Drive Single Active Coil (D9, D10, D11, or D12 HIGH)<br/>stepCounter++<br/>delay(delayValue = 2 ms)"]

    DriveCoils --> CheckFullRev{"stepCounter % 2048 == 0?"}
    CheckFullRev -- "Yes (1 Full Revolution)" --> UpdateTurn["turnCounter++<br/>latchPin LOW<br/>shiftOut(MSBFIRST, digitBytes[turnCounter % 10])<br/>latchPin HIGH<br/>Serial.println(turnCounter)"]
    CheckFullRev -- "No" --> CheckLimit{"turnCounter >= stop_turn (3)?"}
    UpdateTurn --> CheckLimit

    CheckLimit -- "Yes (3 Revolutions Done)" --> ReverseCycle["Set Motor Coils D9..D12 LOW<br/>Display '0' (digitBytes[0] = 126)<br/>delay(2000) ms Pause<br/>direction_rotation = -direction_rotation<br/>turnCounter = 0; stepCounter = 0"]
    CheckLimit -- "No" --> MainLoop
    ReverseCycle --> MainLoop
```

---

## 3. Custom Wiring `digitBytes[10]` Lookup Table (`incomplete_turn_and_LED.ino`)

Bit ordering (`MSBFIRST`): **`Bit 7 = DP, Bit 6 = A, Bit 5 = B, Bit 4 = C, Bit 3 = D, Bit 2 = E, Bit 1 = F, Bit 0 = G`**

| Digit | Binary (`DP A B C D E F G`) | Hex | Decimal | Lit Segments |
| :---: | :---: | :---: | :---: | :--- |
| **0** | `0b01111110` | `0x7E` | `126` | `A, B, C, D, E, F` |
| **1** | `0b00110000` | `0x30` | `48` | `B, C` |
| **2** | `0b01101101` | `0x6D` | `109` | `A, B, D, E, G` |
| **3** | `0b01111001` | `0x79` | `121` | `A, B, C, D, G` |
| **4** | `0b00110011` | `0x33` | `51` | `B, C, F, G` |
| **5** | `0b01011011` | `0x5B` | `91` | `A, C, D, F, G` |
| **6** | `0b01011111` | `0x5F` | `95` | `A, C, D, E, F, G` |
| **7** | `0b01110000` | `0x70` | `112` | `A, B, C` |
| **8** | `0b01111111` | `0x7F` | `127` | `A, B, C, D, E, F, G` |
| **9** | `0b01111011` | `0x7B` | `123` | `A, B, C, D, F, G` |
