# Lab 1 (`mech_lab_final`) — Architecture, Signal Timelines & Variant Evolution

## 1. Overview & Sketch Inventory

The `mech_lab_final/` directory captures two foundational mechatronics control tracks from Lab 1:
1. **Track A — Digital Button & Multi-LED State Control**: Progression from broken combinational button logic (`mech_lab_alternative.ino`) to working combinational blinking (`mech_lab_1_finished.ino`) and finally a debounced, edge-triggered state machine using internal pull-up resistors (`mech_lab_1_.ino`).
2. **Track B — Analog Potentiometer & 4-Channel PWM Voltage-Threshold Control**: Progression from an incomplete 2-LED fader (`mech-design-lab-fail.ino`) to the full 4V analog comparator and non-blocking dual-LED alternating flasher (`mech_lab_final.ino`).

| Sketch Path | Track | Status | Key Behavior & Architectural Notes |
| :--- | :--- | :--- | :--- |
| `mech_lab_alternative/mech_lab_alternative.ino` | Track A (Buttons) | **Broken (No Compile)** | Identifier typo (`button2pin` vs `button2Pin`), macro case error (`High` vs `HIGH`), duplicate condition (`button2State == HIGH && button2State == HIGH`) with empty body `{}`. |
| `mech_lab_1_finished/mech_lab_1_finished.ino` | Track A (Buttons) | **Working (Blocking)** | Active-HIGH combinational logic on Pins 2 & 3 driving LEDs on Pins 13, 12, 11 with 500 ms blocking blink delays. |
| `mech_lab_1_finished/mech_lab_1_/mech_lab_1_.ino` | Track A (Buttons) | **Refactored (FSM)** | Uses `INPUT_PULLUP`, LED pin array `{13, 12, 4}`, falling-edge detection (`HIGH -> LOW`), modulo cycling (`(currentLED + 1) % 3`), and dedicated reset button. |
| `mech-design-lab-fail/mech-design-lab-fail.ino` | Track B (PWM/Pot) | **Incomplete Spec** | Fades Red (Pin 3) & Blue (Pin 5) between PWM `0` and `204` (4V equivalent) with pot-controlled delay (`5–100 ms`), leaving Green (Pin 6) & Yellow (Pin 9) permanently OFF. |
| `mech_lab_final.ino` | Track B (PWM/Pot) | **Final Working** | Implements 4V ADC comparator (`VOLTAGE_THRESHOLD = 819` on `A0`). Below 4V: Green ON. At/above 4V: Yellow ON + non-blocking `millis()` Red/Blue alternating flasher (250 ms). |

---

## 2. Hardware Pinout Tables

### Track A: Digital Button & 3-LED Variants

| Signal / Role | `mech_lab_alternative.ino` | `mech_lab_1_finished.ino` | `mech_lab_1_.ino` (FSM) | Electrical Configuration |
| :--- | :--- | :--- | :--- | :--- |
| **Button 1 (Cycle / Ch A)** | Digital Pin `2` (`INPUT`) | Digital Pin `2` (`INPUT`) | Digital Pin `2` (`INPUT_PULLUP`) | External pull-down (`finished`) vs internal pull-up (`mech_lab_1_`) |
| **Button 2 (Reset / Ch B)** | Digital Pin `7` (`INPUT`) | Digital Pin `3` (`INPUT`) | Digital Pin `7` (`INPUT_PULLUP`) | Active-HIGH (`finished`) vs Active-LOW falling edge (`mech_lab_1_`) |
| **LED 1** | Digital Pin `13` (`OUTPUT`) | Digital Pin `13` (`OUTPUT`) | Digital Pin `13` (`ledPins[0]`) | 220 $\Omega$ series current-limiting resistor |
| **LED 2** | Digital Pin `12` (`OUTPUT`) | Digital Pin `12` (`OUTPUT`) | Digital Pin `12` (`ledPins[1]`) | 220 $\Omega$ series current-limiting resistor |
| **LED 3** | Digital Pin `4` (`OUTPUT`) | Digital Pin `11` (`OUTPUT`) | Digital Pin `4` (`ledPins[2]`) | 220 $\Omega$ series current-limiting resistor |

### Track B: Potentiometer & 4-LED PWM Variants (`mech-design-lab-fail.ino` & `mech_lab_final.ino`)

| Component | Arduino Pin | Direction / Mode | Signal Domain | Role in `mech-design-lab-fail.ino` | Role in `mech_lab_final.ino` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Potentiometer Wiper** | `A0` (`POT_PIN`) | `INPUT` (10-bit ADC) | `0–1023` (`0.0–5.0 V`) | Maps to `pulseDelay` (`5–100 ms`) | Comparator input vs `819` ($\approx 4.00\text{ V}$) |
| **Red LED** | `D3` (`RED_LED_PIN`) | `OUTPUT` (PWM) | `0–255` | Triangle-wave fade `0 <-> 204` | `0` ($<4\text{V}$); alternates `255`/`0` every `250 ms` ($\ge 4\text{V}$) |
| **Blue LED** | `D5` (`BLUE_LED_PIN`) | `OUTPUT` (PWM) | `0–255` | Triangle-wave fade `0 <-> 204` | `0` ($<4\text{V}$); alternates `0`/`255` every `250 ms` ($\ge 4\text{V}$) |
| **Green LED** | `D6` (`GREEN_LED_PIN`) | `OUTPUT` (PWM) | `0–255` | Permanently `0` (OFF) | `255` ON ($<4\text{V}$); `0` OFF ($\ge 4\text{V}$) |
| **Yellow LED** | `D9` (`YELLOW_LED_PIN`) | `OUTPUT` (PWM) | `0–255` | Permanently `0` (OFF) | `0` OFF ($<4\text{V}$); `255` ON steady ($\ge 4\text{V}$) |

---

## 3. Control Flowcharts

### 3.1 Final PWM Voltage-Threshold Controller (`mech_lab_final.ino`)

```mermaid
flowchart TD
    Start([Power On / Reset]) --> Setup["setup():
    Serial.begin(9600)
    pinMode(D3, D5, D6, D9, OUTPUT)
    pinMode(A0, INPUT)"]
    Setup --> ReadADC["loop():
    potValue = analogRead(A0)"]
    ReadADC --> CheckThresh{"potValue < 819
    (V_in < 4.0 V)?"}

    CheckThresh -- "Yes (< 4.0 V)" --> Below4V["Green (D6) = 255 (ON)
    Red (D3) = 0 (OFF)
    Blue (D5) = 0 (OFF)
    Yellow (D9) = 0 (OFF)
    redBlueToggle = false"]
    Below4V --> Telemetry

    CheckThresh -- "No (>= 4.0 V)" --> Above4V["Green (D6) = 0 (OFF)
    Yellow (D9) = 255 (ON)"]
    Above4V --> CheckTimer{"millis() - lastFlashTime
    >= 250 ms?"}
    CheckTimer -- "Yes" --> Toggle["redBlueToggle = !redBlueToggle
    lastFlashTime = currentTime"]
    CheckTimer -- "No" --> ApplyToggle
    Toggle --> ApplyToggle{"redBlueToggle == true?"}

    ApplyToggle -- "true" --> RedOn["Red (D3) = 255 (ON)
    Blue (D5) = 0 (OFF)"]
    ApplyToggle -- "false" --> BlueOn["Red (D3) = 0 (OFF)
    Blue (D5) = 255 (ON)"]

    RedOn --> Telemetry
    BlueOn --> Telemetry

    Telemetry["Serial Debug Output:
    Pot Value, Voltage, Active Mode"] --> LoopDelay["delay(10)"]
    LoopDelay --> ReadADC
```

### 3.2 Edge-Triggered Button State Machine (`mech_lab_1_.ino`)

```mermaid
stateDiagram-v2
    [*] --> AllOff_Idx0 : setup() [All LEDs LOW, currentLED = 0]

    state "Active Cycling States" as Cycling {
        AllOff_Idx0 : currentLED = 0 (All OFF after reset)
        LED1_Active : currentLED = 1 (D12 HIGH, D13/D4 LOW)
        LED2_Active : currentLED = 2 (D4 HIGH, D13/D12 LOW)
        LED0_Active : currentLED = 0 (D13 HIGH, D12/D4 LOW)

        AllOff_Idx0 --> LED1_Active : Btn1 Falling Edge (D2 HIGH->LOW)\nD13=LOW, currentLED=1, D12=HIGH
        LED1_Active --> LED2_Active : Btn1 Falling Edge (D2 HIGH->LOW)\nD12=LOW, currentLED=2, D4=HIGH
        LED2_Active --> LED0_Active : Btn1 Falling Edge (D2 HIGH->LOW)\nD4=LOW, currentLED=0, D13=HIGH
        LED0_Active --> LED1_Active : Btn1 Falling Edge (D2 HIGH->LOW)\nD13=LOW, currentLED=1, D12=HIGH
    }

    Cycling --> AllOff_Idx0 : Btn2 Falling Edge (D7 HIGH->LOW)\nAll LEDs = LOW, currentLED = 0, delay(500)
```

---

## 4. Signal & Timing Sequence (`mech_lab_final.ino`)

When `potValue` crosses `819` ($4.0\text{ V}$), the controller transitions immediately (within the `10 ms` loop period) from steady Green output to steady Yellow output plus a non-blocking `250 ms` alternating Red/Blue square wave (500 ms full period = 2.0 Hz):

```mermaid
sequenceDiagram
    participant Pot as Potentiometer (A0)
    participant MCU as Arduino Loop (10 ms tick)
    participant D6 as Green LED (D6)
    participant D9 as Yellow LED (D9)
    participant D3 as Red LED (D3)
    participant D5 as Blue LED (D5)

    Note over Pot,D5: Regime 1: V_A0 < 4.0 V (potValue < 819)
    Pot->>MCU: analogRead(A0) = 512 (2.50 V)
    MCU->>D6: analogWrite(255) [ON]
    MCU->>D9: analogWrite(0) [OFF]
    MCU->>D3: analogWrite(0) [OFF]
    MCU->>D5: analogWrite(0) [OFF]

    Note over Pot,D5: Threshold Crossing: V_A0 >= 4.0 V (potValue >= 819) at t = 0 ms
    Pot->>MCU: analogRead(A0) = 850 (4.15 V)
    MCU->>D6: analogWrite(0) [OFF]
    MCU->>D9: analogWrite(255) [ON]
    Note right of MCU: millis() - lastFlashTime >= 250 ms -> redBlueToggle = true
    MCU->>D3: analogWrite(255) [ON]
    MCU->>D5: analogWrite(0) [OFF]

    Note over Pot,D5: t = 250 ms (Second Flash Half-Cycle)
    Pot->>MCU: analogRead(A0) = 850 (4.15 V)
    Note right of MCU: millis() - lastFlashTime >= 250 ms -> redBlueToggle = false
    MCU->>D3: analogWrite(0) [OFF]
    MCU->>D5: analogWrite(255) [ON]

    Note over Pot,D5: t = 500 ms (Third Flash Half-Cycle)
    Pot->>MCU: analogRead(A0) = 850 (4.15 V)
    Note right of MCU: millis() - lastFlashTime >= 250 ms -> redBlueToggle = true
    MCU->>D3: analogWrite(255) [ON]
    MCU->>D5: analogWrite(0) [OFF]
```

---

## 5. Variant Evolution & Bug-Fix Analysis

### 5.1 Track A Evolution: `mech_lab_alternative.ino` $\rightarrow$ `mech_lab_1_finished.ino` $\rightarrow$ `mech_lab_1_.ino`

```mermaid
flowchart LR
    A["mech_lab_alternative.ino
    ❌ Compile Errors:
    - button2pin vs button2Pin
    - High vs HIGH
    ❌ Logic Bug:
    - button2State && button2State
    - Empty 3rd LED branch"] --> B["mech_lab_1_finished.ino
    ✅ Compiles & Runs
    - Active-HIGH buttons (D2, D3)
    - Blinks D13, D12, or D11 (both)
    ⚠️ Quirk:
    - Sequential if-blocks double-blink
      D11 when both buttons held"] --> C["mech_lab_1_.ino
    ✅ Clean FSM Architecture
    - INPUT_PULLUP (no ext resistors)
    - Falling-edge detection
    - Modulo-3 array cycling
    - Dedicated Reset on D7"]
```

1. **Compile-Time Fixes (`mech_lab_alternative.ino` $\rightarrow$ `mech_lab_1_finished.ino`)**:
   - Fixed identifier mismatch (`const int button2pin = 7;` referenced as `button2Pin`).
   - Fixed C++ case-sensitive constant (`High` $\rightarrow$ `HIGH`).
   - Replaced the dead branch `else if (button2State == HIGH && button2State == HIGH) {}` with nested `if (buttonState == HIGH) { if (buttonState2 == HIGH) ... }` so the third LED (`ledPin3 = 11`) actually actuates when both buttons are pressed.
2. **State & Debounce Refactoring (`mech_lab_1_finished.ino` $\rightarrow$ `mech_lab_1_.ino`)**:
   - Switched from level-triggered blocking `delay(500)` loops to edge-triggered transitions (`lastButton1State == HIGH && button1State == LOW`) with `INPUT_PULLUP`.
   - Replaced scalar pin variables (`ledPin`, `ledPin2`, `ledPin3`) with an indexed array `const int ledPins[3] = {13, 12, 4}` and modulo arithmetic `currentLED = (currentLED + 1) % 3`.

### 5.2 Track B Evolution: `mech-design-lab-fail.ino` $\rightarrow$ `mech_lab_final.ino`

- **Missing Comparator & Inactive Channels in `mech-design-lab-fail.ino`**:
  - Hardcoded `analogWrite(GREEN_LED_PIN, 0)` and `analogWrite(YELLOW_LED_PIN, 0)` in `setup()`.
  - Used `A0` to vary fade step delay (`pulseDelay = map(potValue, 0, 1023, 5, 100)`) and drove `RED_LED_PIN` and `BLUE_LED_PIN` with the exact same `brightness` value (`0..204`), rather than switching modes at 4V.
- **Full Spec Implementation in `mech_lab_final.ino`**:
  - Calculated the exact 10-bit ADC threshold for $4.0\text{ V}$ on a $5.0\text{ V}$ reference:
    $$\text{ADC}_{4\text{V}} = \text{round}\left(\frac{4.0\text{ V}}{5.0\text{ V}} \times 1023\right) = \text{round}(818.4) = 819$$
  - Implemented mutually exclusive below-4V (Green steady ON) and at/above-4V (Yellow steady ON + non-blocking `millis()` Red/Blue alternating flasher at `FLASH_INTERVAL = 250 ms`) regimes.
