# Optical RGB Color Classifier & 74HC595 7-Segment Display Diagrams (`led_display_final_working`)

> **Live Interactive Simulator**: [Open 74HC595 & 3D RGB Classifier Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Ball-Sort RGB Classifier (`ball-sort-fsm.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/ball-sort-fsm.html)

Control flowcharts, hardware topology, 3D RGB Euclidean distance classification pipeline, and 7-segment character bitmask tables for `led_display_final_working.ino`, `led_display_finalproject.ino`, and `incomplete_turn_and_LED.ino`.

![7-Segment Multiplexing and 74HC595 Shift Register Architecture](../../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

![Final Project Color Sensor Pipeline](../../visuals/final-project/final_project_color_sensor_pipeline.png)

---

## 1. Sketch Inventory & Hardware Pin Mapping

| Sketch File | Illumination / Actuator Pins | Sensor / Input Pins | 74HC595 Shift Register Pins | Core Algorithm |
| :--- | :--- | :--- | :--- | :--- |
| `led_display_final_working.ino` | `G = D8` (Green LED)<br/>`R = D7` (Red LED)<br/>`B = D12` (Blue LED) | `S = A3` (Photoresistor / Photodetector ADC) | `LATCH_PIN = D2`<br/>`DATA_PIN = D3`<br/>`CLOCK_PIN = D4`<br/>(`LSBFIRST`) | 5-class 3D RGB reflectance calibration (`saved[5][3]`), squared Euclidean distance nearest-neighbor (`bestMatch`), 3-sample temporal stability filter (`REQUIRED_STABLE = 3`), 7-seg letter display |
| `led_display_finalproject.ino` | `commonPin = A0` (`LOW`)<br/>`redPin = D2`<br/>`bluePin = D3`<br/>`greenPin = D4` | None | None | Sequential 1-second RGB illumination test cycle (`Red 1000 ms → Blue 1000 ms → Green 1000 ms`) |
| `incomplete_turn_and_LED.ino` | `ULN2003` Stepper: `D9, D10, D11, D12`<br/>Status LED: `D13` (`HIGH`) | None | `latchPin = D2`<br/>`dataPin = D3`<br/>`clockPin = D4`<br/>(`MSBFIRST`) | 8-bit startup segment mapping walk (`1 << i`, `3000 ms`/bit), bidirectional 3-revolution stepper cycle (`2048 steps/rev`), live rotation counter (`0..3`) on 7-seg |

---

## 2. `led_display_final_working.ino` — Optical Color Sensing & 7-Segment Classification Architecture

The sketch implements an active optical reflectance spectrometer using sequential RGB strobe illumination (`G=D8`, `R=D7`, `B=D12`) and an analog photodetector (`S=A3`). Each scan measures a 3-element reflectance vector $\mathbf{x} = [x_G, x_R, x_B]^T$, compares it against 5 calibrated reference vectors $\mathbf{s}_i \in \mathbb{R}^3$ via squared Euclidean distance, applies a 3-frame consistency debounce filter, and shifts the corresponding character glyph (`Y, G, r, b, -`) to a 7-segment display via a `74HC595` (`LSBFIRST`).

```mermaid
flowchart TD
    Start(["setup():<br/>G=D8, R=D7, B=D12 OUTPUT<br/>LATCH=D2, DATA=D3, CLOCK=D4 OUTPUT<br/>S=A3 Analog Input, Serial 9600"]) --> Loop["loop()"]

    Loop --> CheckSerial{"Serial.available()?"}
    CheckSerial -- "cmd == 't' or 'T'" --> Calibrate["calibrate():<br/>For i = 0..4 (Yellow, Green, Red, Blue, No Ball):<br/>Prompt user → waitEnter() → getColor(saved[i])<br/>calibrated = true"]
    CheckSerial -- "cmd == 'p' or 'P'" --> PrintCal["printColors():<br/>Print saved[0..4][G, R, B] to Serial"]
    CheckSerial -- "None" --> CheckCal{"calibrated == true?"}
    Calibrate --> CheckCal
    PrintCal --> CheckCal

    CheckCal -- "No" --> Loop
    CheckCal -- "Yes" --> GetColor["getColor(now): Sequential RGB Reflectance Scan<br/>1. now[0] = readOne(G [D8]): HIGH 300ms → 10x analogRead(A3) avg (50ms) → LOW 100ms<br/>2. now[1] = readOne(R [D7]): HIGH 300ms → 10x analogRead(A3) avg (50ms) → LOW 100ms<br/>3. now[2] = readOne(B [D12]): HIGH 300ms → 10x analogRead(A3) avg (50ms) → LOW 100ms"]

    GetColor --> Classifier["bestMatch(now): Nearest-Neighbor Classifier<br/>For i = 0..4:<br/>d²(now, saved[i]) = (now[0]-saved[i][0])² + (now[1]-saved[i][1])² + (now[2]-saved[i][2])²<br/>Return index i with minimum d²"]

    Classifier --> StabilityCheck{"match == lastMatch?"}
    StabilityCheck -- "Yes" --> IncCount["matchCount++"]
    StabilityCheck -- "No" --> ResetCount["matchCount = 0"]

    IncCount --> SaveLast["lastMatch = match"]
    ResetCount --> SaveLast

    SaveLast --> Debounce{"matchCount >= 3 AND<br/>match != stableMatch?"}
    Debounce -- "Yes (New Stable Class)" --> UpdateDisplay["stableMatch = match<br/>Serial.println(names[stableMatch])<br/>showColorLetter(stableMatch) → sendToDisplay(pattern)<br/>(LATCH LOW → shiftOut LSBFIRST → LATCH HIGH)"]
    Debounce -- "No" --> Delay50["delay(50)"]
    UpdateDisplay --> Delay50
    Delay50 --> Loop
```

---

## 3. 7-Segment Color Character Bitmask Table (`showColorLetter()` in `led_display_final_working.ino`)

Shifted out via `shiftOut(DATA_PIN, CLOCK_PIN, LSBFIRST, pattern)`:

| `colorIndex` | Class Name | Bitmask Expression | Binary (`Bit 7 .. Bit 0`) | Hex | Decimal | Displayed Glyph |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **0** | `"Yellow"` | `(1<<2)\|(1<<1)\|(1<<6)\|(1<<5)\|(1<<4)` | `0b01110110` | `0x76` | `118` | **`y`** |
| **1** | `"Green"` | `(1<<2)\|(1<<7)\|(1<<1)\|(1<<6)\|(1<<5)\|(1<<4)` | `0b11110110` | `0xF6` | `246` | **`g`** |
| **2** | `"Red"` | `(1<<3)\|(1<<1)` | `0b00001010` | `0x0A` | `10` | **`r`** |
| **3** | `"Blue"` | `(1<<2)\|(1<<1)\|(1<<5)\|(1<<3)\|(1<<4)` | `0b00111110` | `0x3E` | `62` | **`b`** |
| **4** | `"No Ball"` | `(1<<7)\|(1<<1)\|(1<<4)` | `0b10010010` | `0x92` | `146` | **`n` / `-`** |

---

## 4. `incomplete_turn_and_LED.ino` — Stepper Rotation Counter & 7-Segment Diagnostic Flowchart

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
