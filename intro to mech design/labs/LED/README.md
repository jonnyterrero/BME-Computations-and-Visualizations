# PWM LED Control, Breathing Ramp & Voltage-Threshold Diagrams

> **Live Interactive Simulator**: [Open PWM & 4.00V Comparator Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

Visual architecture, ADC-to-PWM scaling pipelines, triangular breathing waveforms, and voltage-threshold state machines for all sketches in `labs/LED/`.

![PWM LED Waveforms and Voltage Control](../../visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png)

---

## 1. Sketch Inventory & Hardware Pin Mapping

| Sketch File | Input Pins | Output LED Pins (`220Ω` Series Resistors) | PWM / Control Parameters | Operating Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `LED.ino` / `LED (1).ino` | `buttonPin = D2`<br/>`buttonPin2 = D3` | `ledPin = D13`<br/>`ledPin2 = D12`<br/>`ledPin3 = D11` | Digital `HIGH`/`LOW`, `delay(500)` ms | Dual-button combinational logic: both pressed blinks `D11`; `D2` only blinks `D13`; `D3` only blinks `D12`; none turns all OFF |
| `PWM_LED_Control.ino` | `POT_PIN = A0` (10-bit ADC `0..1023`) | `RED = D3`, `BLUE = D5`, `GREEN = D6`, `YELLOW = D9` | `pwmValue = map(potValue, 0, 1023, 0, 255)`, `delay(10)` ms | Proportional 4-channel PWM brightness tracking potentiometer wiper voltage ($0\text{–}5\text{V}$) |
| `PWM_LED_Pulse.ino` | None (Autonomous) | `RED = D3`, `BLUE = D5`, `GREEN = D6`, `YELLOW = D9` | `MAX_PWM_VALUE = 204` ($4.0\text{V}$), `fadeAmount = ±5`, `pulseDelay = 30 ms` | Continuous triangular breathing wave between $0\text{V}$ (`PWM = 0`) and $4.0\text{V}$ (`PWM = 204`, 80% duty cycle) |
| `PWM_LED_RedBlue_Pulse.ino` | `POT_PIN = A0` (Speed control) | `RED = D3`, `BLUE = D5` (Active)<br/>`GREEN = D6`, `YELLOW = D9` (Forced `0`) | `MAX_PWM_VALUE = 204` ($4.0\text{V}$), `fadeAmount = ±5`, `pulseDelay = map(pot, 0, 1023, 5, 100)` ms | Variable-frequency Red/Blue triangular pulse ($T_{\text{cycle}} \approx 0.41\text{ s}$ at `5 ms` step to $8.16\text{ s}$ at `100 ms` step) |
| `PWM_LED_Voltage_Control.ino` | `POT_PIN = A0` (Threshold + Yellow dimmer) | `RED = D3`, `BLUE = D5`, `GREEN = D6`, `YELLOW = D9` | `VOLTAGE_THRESHOLD = 819` ($4.0\text{V}$), `FLASH_INTERVAL = 250 ms` | Yellow tracks pot (`0..255`); $< 4\text{V}$: Green ON (`255`); $\ge 4\text{V}$: Green OFF, Red & Blue alternate out-of-phase every `250 ms` |

---

## 2. Potentiometer ADC-to-PWM Hardware & Signal Processing Pipeline

The Arduino Uno's 10-bit successive-approximation ADC (`analogRead(A0)`) quantizes the $0\text{–}5\text{V}$ potentiometer wiper voltage into integers $0\text{–}1023$. The `map()` function linearly scales this reading into an 8-bit timer compare value ($0\text{–}255$) driving hardware PWM timers (`Timer2` on `D3`, `Timer0` on `D5`/`D6`, `Timer1` on `D9`), producing an effective average voltage $V_{\text{eff}} = \frac{\text{PWM}}{255} \times 5.0\text{V}$.

```mermaid
flowchart LR
    subgraph AnalogFrontEnd["Analog Input Stage"]
        POT["10kΩ Potentiometer<br/>5V — Wiper — GND"]
        ADC["Pin A0: 10-Bit ADC<br/>potValue = analogRead(A0)<br/>Range: 0 .. 1023<br/>(4.88 mV / LSB)"]
        POT -->|"V_in (0.0V - 5.0V)"| ADC
    end

    subgraph DigitalControl["ATmega328P Control & Scaling"]
        MAP["Linear Scaling:<br/>map(potValue, 0, 1023, 0, 255)<br/>Duty Cycle D = pwmValue / 255"]
        COMP{"Threshold Comparator<br/>potValue >= 819?<br/>(V_in >= 4.00V)"}
        RAMP["Triangular Ramp Generator<br/>brightness += fadeAmount (±5)<br/>Clamped [0 .. 204 (4.0V)]"]
        ADC --> MAP
        ADC --> COMP
        ADC -->|"map(0..1023, 5..100 ms)"| RAMP
    end

    subgraph OutputStage["4-Channel Hardware PWM Output Stage (220Ω Series Resistors)"]
        Y_LED["Pin D9 (Timer1, 490 Hz)<br/>Yellow LED: Continuous PWM (0..255)"]
        G_LED["Pin D6 (Timer0, 976 Hz)<br/>Green LED: ON (255) when V_in < 4.0V"]
        RB_LED["Pins D3 (490 Hz) & D5 (976 Hz)<br/>Red & Blue LEDs:<br/>250 ms Alternating Strobe (V_in >= 4.0V)<br/>or 0..204 Triangular Breathing"]
    end

    MAP -->|"analogWrite(9, yellowBrightness)"| Y_LED
    COMP -- "Below 4V (< 819)" --> G_LED
    COMP -- "At/Above 4V (>= 819)" --> RB_LED
    RAMP -->|"analogWrite(3,5, brightness)"| RB_LED
```

---

## 3. Voltage-Threshold Control State Machine (`PWM_LED_Voltage_Control.ino`)

```mermaid
flowchart TD
    Start(["loop() Start (10 ms Period)"]) --> ReadADC["potValue = analogRead(A0)<br/>(0..1023 → 0.00V..5.00V)"]
    ReadADC --> ScaleYellow["yellowBrightness = map(potValue, 0, 1023, 0, 255)<br/>analogWrite(YELLOW_LED_PIN [D9], yellowBrightness)"]
    ScaleYellow --> CheckThresh{"potValue < 819?<br/>(V_in < 4.00V)"}

    CheckThresh -- "Yes: Below 4.0V Mode" --> GreenMode["analogWrite(GREEN_LED_PIN [D6], 255)<br/>analogWrite(RED_LED_PIN [D3], 0)<br/>analogWrite(BLUE_LED_PIN [D5], 0)<br/>redBlueToggle = false"]
    GreenMode --> SerialLog["Print V_in, Yellow PWM, and Active Mode to Serial (9600 baud)"]

    CheckThresh -- "No: At/Above 4.0V Alarm Mode" --> KillGreen["analogWrite(GREEN_LED_PIN [D6], 0)"]
    KillGreen --> CheckTimer{"millis() - lastFlashTime >= 250 ms?"}
    CheckTimer -- "Yes" --> FlipToggle["redBlueToggle = !redBlueToggle<br/>lastFlashTime = currentTime"]
    CheckTimer -- "No" --> ApplyToggle{"redBlueToggle == true?"}
    FlipToggle --> ApplyToggle

    ApplyToggle -- "True (Red Phase)" --> RedPhase["analogWrite(RED_LED_PIN [D3], 255)<br/>analogWrite(BLUE_LED_PIN [D5], 0)"]
    ApplyToggle -- "False (Blue Phase)" --> BluePhase["analogWrite(RED_LED_PIN [D3], 0)<br/>analogWrite(BLUE_LED_PIN [D5], 255)"]

    RedPhase --> SerialLog
    BluePhase --> SerialLog
    SerialLog --> Delay10["delay(10)"] --> EndLoop(["Next Iteration"])
```

---

## 4. Triangular Breathing Ramp & Variable-Speed Potentiometer Modulation (`PWM_LED_Pulse.ino` & `PWM_LED_RedBlue_Pulse.ino`)

Both pulse sketches cap peak LED drive at **$4.0\text{V}$ effective voltage** (`MAX_PWM_VALUE = 204`, or $80\%$ duty cycle on a $5.0\text{V}$ rail) and increment/decrement `brightness` by `fadeAmount = 5` per step. Because `204` is not an exact multiple of `5`, the ramp steps `0 → 5 → 10 → ... → 200 → 205` (41 steps, reversing direction at `205 >= 204`) and descends `205 → 200 → ... → 5 → 0` (41 steps, reversing at `0 <= 0`).

```mermaid
flowchart TD
    Init(["setup():<br/>RED=D3, BLUE=D5, GREEN=D6, YELLOW=D9<br/>MAX_PWM_VALUE = 204 (4.0V Peak)<br/>brightness = 0, fadeAmount = +5"]) --> LoopStart["loop() Iteration"]

    LoopStart --> CheckVariant{"Sketch Variant?"}
    CheckVariant -- "PWM_LED_Pulse.ino" --> FixedDelay["pulseDelay = 30 ms (Fixed)<br/>Write brightness to D3, D5, D6, D9"]
    CheckVariant -- "PWM_LED_RedBlue_Pulse.ino" --> PotDelay["potValue = analogRead(A0)<br/>pulseDelay = map(potValue, 0, 1023, 5, 100) ms<br/>Write brightness to D3 (Red) & D5 (Blue);<br/>D6 (Green) = 0, D9 (Yellow) = 0"]

    FixedDelay --> StepBrightness["brightness = brightness + fadeAmount"]
    PotDelay --> StepBrightness

    StepBrightness --> CheckBounds{"brightness <= 0 OR<br/>brightness >= 204?"}
    CheckBounds -- "Yes (Apex or Trough Reached)" --> ReverseDir["fadeAmount = -fadeAmount"]
    CheckBounds -- "No" --> WaitDelay["delay(pulseDelay)"]
    ReverseDir --> WaitDelay
    WaitDelay --> LoopStart
```

---

## 5. Dual-Button Combinational LED Logic (`LED.ino`)

```mermaid
flowchart TD
    ReadBtns(["Read Digital Inputs:<br/>buttonState = digitalRead(D2)<br/>buttonState2 = digitalRead(D3)"]) --> B1{"buttonState (D2) == HIGH?"}

    B1 -- "Yes" --> B1_B2{"buttonState2 (D3) == HIGH?"}
    B1_B2 -- "Yes (Both Pressed)" --> Blink3_A["Blink ledPin3 (D11):<br/>HIGH 500 ms → LOW 500 ms"]
    B1_B2 -- "No (Only D2 Pressed)" --> Blink1["Blink ledPin (D13):<br/>HIGH 500 ms → LOW 500 ms"]

    B1 -- "No" --> CheckB2{"buttonState2 (D3) == HIGH?"}
    Blink3_A --> CheckB2
    Blink1 --> CheckB2

    CheckB2 -- "Yes" --> B2_B1{"buttonState (D2) == HIGH?"}
    B2_B1 -- "Yes (Both Pressed)" --> Blink3_B["Blink ledPin3 (D11) Again:<br/>HIGH 500 ms → LOW 500 ms"]
    B2_B1 -- "No (Only D3 Pressed)" --> Blink2["Blink ledPin2 (D12):<br/>HIGH 500 ms → LOW 500 ms"]

    CheckB2 -- "No (D3 LOW)" --> AllOff["Force All LEDs LOW:<br/>D13 = LOW, D12 = LOW, D11 = LOW"]
    Blink3_B --> Done(["Loop Repeat"])
    Blink2 --> Done
    AllOff --> Done
```
