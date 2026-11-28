# 4-Digit 7-Segment Multiplexing & 74HC595 Shift-Register Diagrams

> **Live Interactive Simulator**: [Open 7-Segment & 74HC595 TDM Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

Visual architecture, hardware pinouts, segment bitmask lookup tables, and time-division multiplexing (TDM) timing diagrams for the `4_digit_seven_segment_collection` and `incomplete_turn_and_LED` lab sketches.

![7-Segment Multiplexing and 74HC595 Shift Register Architecture](../../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

---

## 1. Sketch Inventory & Hardware Pin Mapping

| Sketch File | Display Architecture | 74HC595 Pins (`LATCH`, `DATA`, `CLOCK`) | Digit Select Pins (`D1..D4`) | Stepper Pins (`IN1..IN4`) | Multiplexing / Timing Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `mech_design_lab_4_digit-seven-segment_1.ino` | 4-Digit 7-Seg + 74HC595 + Stepper | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | `{5, 6, 7, 8}` (Active-HIGH in v1) | `9, 10, 11, 12` | Blocking `micros()` 2 ms step window calling `refreshDisplay()` |
| `mech_design_lab_4_digit_seven_segment_1_fixed.ino` | 4-Digit 7-Seg + 74HC595 + Stepper | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | `{8, 7, 6, 5}` (Active-LOW Common Cathode fix) | `9, 10, 11, 12` | Blocking `micros()` 2 ms step window + 2000 ms pause loop |
| `mech_design_lab_4_digit-seven-segment_2.ino` | 4-Digit 7-Seg + 74HC595 + Stepper | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | `{5, 6, 7, 8}` | `9, 10, 11, 12` | Non-blocking `millis()` (`delayValue = 10 ms`), free-running `refreshDisplay()` |
| `mech_design_lab_4_digit_seven_segment_3.ino` | 4-Digit 7-Seg + 74HC595 + Stepper | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | `{5, 6, 7, 8}` | `9, 10, 11, 12` | Non-blocking `millis()` (`delayValue = 10 ms`), precomputed `STEPS_TO_MM` |
| `mech_design_lab_4_pt2.ino` / `shift_register_7segment.ino` | 1-Digit 7-Seg + 74HC595 | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | Single Common | N/A | `1000 ms` blocking `delay(1000)` per digit (`MSBFIRST`) |
| `incomplete_turn_and_LED.ino` | 1-Digit 7-Seg + 74HC595 + Stepper + Status LED | `D2` (Pin 12), `D3` (Pin 14), `D4` (Pin 11) | Single Common (`D13` Status LED) | `9, 10, 11, 12` | 8-bit startup segment walk (`3000 ms`/bit), updates digit per full revolution (`stop_turn = 3`) |

---

## 2. Direct-Drive 12-Pin Multiplexing vs. 7-Pin (74HC595 + 4 Digit Commons) Architecture

A standard 4-digit 7-segment display has **12 pins**: 8 shared segment anode pins (`A, B, C, D, E, F, G, DP`) and 4 digit common-cathode select pins (`D1, D2, D3, D4`). Driving all 12 pins directly consumes nearly all digital GPIOs on an Arduino Uno, leaving insufficient pins for the 4-phase `ULN2003` stepper driver (`D9–D12`). Inserting a **74HC595 8-bit serial-in, parallel-out (SIPO) shift register** compresses the 8 segment lines down to **3 SPI-like GPIO pins (`DATA = D3`, `CLOCK = D4`, `LATCH = D2`)**, reducing total display pin count from **12 pins to 7 pins**.

```mermaid
flowchart LR
    subgraph DirectDrive["Direct-Drive 12-Pin GPIO Topology (No Shift Register)"]
        direction TB
        MCU1["Arduino Uno<br/>(12 GPIOs Required)"]
        SEG_DIRECT["8 Segment Anodes<br/>(A, B, C, D, E, F, G, DP)<br/> via 8x 220Ω Resistors"]
        DIG_DIRECT["4 Digit Cathodes<br/>(D1, D2, D3, D4)"]
        DISP1["4-Digit 7-Segment Display<br/>(Time-Division Multiplexed)"]
        MCU1 -->|"8 GPIO Pins"| SEG_DIRECT --> DISP1
        MCU1 -->|"4 GPIO Pins"| DIG_DIRECT --> DISP1
    end

    subgraph ShiftRegDrive["74HC595 + 4 Digit Select Topology (7 GPIOs Total)"]
        direction TB
        MCU2["Arduino Uno<br/>(D2..D8 = 7 GPIOs,<br/>D9..D12 Free for Stepper)"]
        SR["74HC595 8-Bit Shift Register<br/>Pin 14: DS (Data)<br/>Pin 11: SH_CP (Clock)<br/>Pin 12: ST_CP (Latch)"]
        QA_QH["Parallel Outputs Q0..Q7<br/>(Segments A..G, DP)<br/>via 8x 220Ω Resistors"]
        DIG_MUX["Digit Select Commons<br/>D1=Pin 8, D2=Pin 7,<br/>D3=Pin 6, D4=Pin 5"]
        DISP2["4-Digit 7-Segment Display<br/>(0000 - 0628 mm Readout)"]

        MCU2 -->|"D3: DATA (DS)<br/>D4: CLOCK (SH_CP)<br/>D2: LATCH (ST_CP)"| SR
        SR -->|"8-Bit Latched Bus"| QA_QH --> DISP2
        MCU2 -->|"4 GPIO Strobes (D5..D8)"| DIG_MUX --> DISP2
    end
```

---

## 3. 74HC595 Serial-to-Parallel Latch Sequence & Anti-Ghosting TDM Loop

In `refreshDisplay()`, blanking all digit select lines **before** shifting out the next byte prevents transient segment bleed ("ghosting") across adjacent digits while the `ST_CP` latch is updated.

```mermaid
sequenceDiagram
    autonumber
    participant Loop as Arduino loop()
    participant Digits as Digit Select Pins (D1..D4)
    participant Latch as LATCH_PIN (D2 / Pin 12)
    participant Shift as DATA (D3) & CLOCK (D4)
    participant Out as 74HC595 Outputs (Q0..Q7)

    Loop->>Digits: Blank all 4 digits (Write HIGH on Common Cathode D8, D7, D6, D5)
    Loop->>Latch: digitalWrite(latchPin, LOW) — Hold output storage register
    Loop->>Shift: shiftOut(dataPin, clockPin, MSBFIRST, SEGMENT_TABLE[digits[currentDigit]])
    Note over Shift: 8 clock pulses on SH_CP (D4) shift bits 7..0 (DP, G, F, E, D, C, B, A) into shift register
    Loop->>Latch: digitalWrite(latchPin, HIGH) — Rising edge copies 8 bits to Q0..Q7 simultaneously
    Latch->>Out: Assert segment anodes A..G for digits[currentDigit]
    Loop->>Digits: Enable active digit: digitalWrite(digitPins[currentDigit], LOW)
    Loop->>Loop: currentDigit = (currentDigit + 1) % 4
```

---

## 4. Non-Blocking Stepper + 4-Digit TDM State Machine (`mech_design_lab_4_digit_seven_segment_3.ino`)

By decoupling the high-frequency `refreshDisplay()` call from the `10 ms` stepper phase timer and `2000 ms` direction-reversal pause timer, all 4 digits remain flicker-free throughout motion and dwell periods.

```mermaid
flowchart TD
    Start(["loop() Pass Start (~kHz)"]) --> Refresh["refreshDisplay()<br/>1. Blank all digits (D5..D8)<br/>2. latchPin LOW → shiftOut(MSBFIRST) → latchPin HIGH<br/>3. Enable digitPins[currentDigit]<br/>4. currentDigit = (currentDigit + 1) % 4"]
    Refresh --> CheckPause{"pausing == true?"}

    CheckPause -- "Yes (In 2 s Dwell)" --> PauseTimer{"millis() - pauseStart >= 2000?"}
    PauseTimer -- "No" --> Return1(["Return (Keep Refreshing Display)"])
    PauseTimer -- "Yes" --> EndPause["pausing = false<br/>direction_rotation = -direction_rotation<br/>turnCounter = 0; stepCounter = 0<br/>computeDistance(); extractDigits()"]
    EndPause --> Return1

    CheckPause -- "No (Stepping Mode)" --> StepTimer{"millis() - lastStepTime >= delayValue (10 ms)?"}
    StepTimer -- "No" --> Return2(["Return (Keep Refreshing Display)"])
    StepTimer -- "Yes" --> UpdateStepTime["lastStepTime = millis()<br/>Compute 4-Step Phase: phase = stepCounter % 4<br/>(Reverse if direction_rotation == -1: phase = 3 - phase)"]

    UpdateStepTime --> EnergizeCoils["Energize ULN2003 Coils (D9, D10, D11, D12)<br/>stepCounter++"]
    EnergizeCoils --> CalcDist["computeDistance():<br/>Forward: stepCounter * STEPS_TO_MM (0 → 628 mm)<br/>Reverse: 628 - stepCounter * STEPS_TO_MM (628 → 0 mm)<br/>Clamp [0, 628]"]
    CalcDist --> SplitDigits["extractDigits():<br/>digits[0] = mm / 1000<br/>digits[1] = (mm % 1000) / 100<br/>digits[2] = (mm % 100) / 10<br/>digits[3] = mm % 10"]
    SplitDigits --> CheckRev{"stepCounter % 2048 == 0?"}
    CheckRev -- "Yes" --> IncTurn["turnCounter++<br/>Serial.println(Rotation & distance_mm)"]
    CheckRev -- "No" --> CheckStop{"turnCounter >= stop_turn (2)?"}
    IncTurn --> CheckStop
    CheckStop -- "Yes" --> EnterPause["De-energize D9..D12 LOW<br/>pausing = true; pauseStart = millis()"]
    CheckStop -- "No" --> EndLoop(["End loop() Pass"])
    EnterPause --> EndLoop
```

---

## 5. Segment Bitmask Lookup Tables

### A. Standard `SEGMENT_TABLE[10]` (`mech_design_lab_4_digit-seven-segment_1..3.ino`)
Bit ordering (`MSBFIRST`): **`Bit 7 = DP, Bit 6 = G, Bit 5 = F, Bit 4 = E, Bit 3 = D, Bit 2 = C, Bit 1 = B, Bit 0 = A`**

| Digit | Binary (`DP G F E D C B A`) | Hex | Decimal | Lit Segments |
| :---: | :---: | :---: | :---: | :--- |
| **0** | `0b00111111` | `0x3F` | `63` | `A, B, C, D, E, F` |
| **1** | `0b00000110` | `0x06` | `6` | `B, C` |
| **2** | `0b01011011` | `0x5B` | `91` | `A, B, D, E, G` |
| **3** | `0b01001111` | `0x4F` | `79` | `A, B, C, D, G` |
| **4** | `0b01100110` | `0x66` | `102` | `B, C, F, G` |
| **5** | `0b01101101` | `0x6D` | `109` | `A, C, D, F, G` |
| **6** | `0b01111101` | `0x7D` | `125` | `A, C, D, E, F, G` |
| **7** | `0b00000111` | `0x07` | `7` | `A, B, C` |
| **8** | `0b01111111` | `0x7F` | `127` | `A, B, C, D, E, F, G` |
| **9** | `0b01101111` | `0x6F` | `111` | `A, B, C, D, F, G` |

### B. Custom Wiring `digitBytes[10]` (`incomplete_turn_and_LED.ino`)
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
