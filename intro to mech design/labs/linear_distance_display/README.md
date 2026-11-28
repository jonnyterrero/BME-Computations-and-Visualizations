# Linear Distance Display & Ultrasonic Trigger Systems — Technical Diagrams

> **Live Interactive Simulator**: [Open HC-SR04 Ultrasonic & Linear Stepper Display Simulator (`mechatronics-labs.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/mechatronics-labs.html) | [Full Course Workbench (`index.html`)](https://jonnyterrero.github.io/Intro-to-Mech-Design/)

![Ultrasonic Distance Zones and Timing](../../visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png)

![7-Segment Multiplexing and 74HC595 Shift Register Architecture](../../visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png)

---

## 1. System Overview & Sketch Comparison

This lab module contains three distinct sensing and actuation architectures:
1. **`linear_distance_display.ino`**: Converts rotational steps of a `28BYJ-48` stepper motor (`ULN2003` driver on pins `D9–D12`) into linear arc-length distance ($r = 50\text{ mm}$, $C = 2\pi r \approx 314.16\text{ mm/rev}$, $628\text{ mm}$ over 2 revolutions) and multiplexes the real-time value onto a 4-digit 7-segment display via a `74HC595` shift register.
2. **`ultrasonic_distance_triggers.ino` & `WIRING.md`**: Measures acoustic time-of-flight using an `HC-SR04` ultrasonic transducer and classifies target distance into discrete spatial zones ($<10\text{ cm}$, $10\text{–}20\text{ cm}$, $20\text{–}30\text{ cm}$, $\ge 30\text{ cm}$) to drive status LEDs and a positional servo (`30°` vs. `90°`).
3. **`ultrasonic_servo_led.ino`**: Expands the ultrasonic zone controller to utilize the full `0°–180°` servo envelope, executing a continuous `0° <-> 180°` sweep (`±10°/step`) when an object breaches the `< 10 cm` critical zone.

| Sketch / File | Primary Hardware | Arduino Pin Map | Core Timing & Conversion | Actuation / Output Profile |
| :--- | :--- | :--- | :--- | :--- |
| `linear_distance_display.ino` | `28BYJ-48` + `ULN2003`, `74HC595`, 4-Digit 7-Seg | Coils: `D9, D10, D11, D12`<br>595: `D2` (Latch), `D3` (Data), `D4` (Clock)<br>Digits: `D5, D6, D7, D8` | Non-blocking `millis()` step interval `10 ms` (`2048 steps/rev`).<br>$\Delta d = \frac{2\pi \cdot 50\text{ mm}}{2048} \approx 0.1534\text{ mm/step}$ | `0 -> 628 mm` (2 revs CW), `2000 ms` pause (coils `LOW`), `628 -> 0 mm` (2 revs CCW), `2000 ms` pause. |
| `linear_distance_display.ino_2.cpp` | Draft merger: Half-step `28BYJ-48` + `74HC595` test | Coils: `D9–D12`<br>595: `D2, D3, D4` | `2 ms` blocking half-step (`2048 steps/rev`, 3 revs) + `1000 ms` shift register test | Intermediate prototype combining 3-rev stepper loop with 7-segment byte shifting (`64`, `121`). |
| `ultrasonic_distance_triggers.ino` | `HC-SR04`, 3 LEDs (`220 Ω`), Standard Servo | `TRIG`: `D12`, `ECHO`: `D13`<br>LEDs: Red `D2`, Yellow `D3`, Green `D4`<br>Servo: `D9` | `10 us` `TRIG` pulse; `pulseIn(D13, HIGH)`<br>$d_{\text{cm}} = \frac{\text{duration} \times 0.034}{2}$<br>Blink: `300 ms`, Loop: `450 ms` | `< 10 cm`: Red blink, Servo `30°`<br>`10–20 cm`: Yellow blink, Servo `90°`<br>`20–30 cm`: LEDs OFF, Servo `90°`<br>`>= 30 cm`: Green ON, Servo `90°` |
| `ultrasonic_distance_triggers/WIRING.md` | `HC-SR04`, 3 Cumulative Bar LEDs (`220 Ω`) | `TRIG`: `D7`, `ECHO`: `D8`<br>LEDs: Zone 1 `D3`, Zone 2 `D5`, Zone 3 `D6` | Thresholds in millimeters (`100 mm`, `200 mm`, `300 mm`), Serial `9600 baud` | `<= 100 mm`: `D3` ON<br>`<= 200 mm`: `D3, D5` ON<br>`<= 300 mm`: `D3, D5, D6` ON<br>`> 300 mm`: All OFF |
| `ultrasonic_servo_led.ino` | `HC-SR04`, 3 LEDs (`220 Ω`), Full-Range Servo | `TRIG`: `D12`, `ECHO`: `D13`<br>LEDs: Red `D2`, Yellow `D3`, Green `D4`<br>Servo: `D9` | `10 us` `TRIG` pulse; $d_{\text{cm}} = \frac{\text{duration} \times 0.034}{2}$<br>Blink: `300 ms`, Loop: `450 ms` | `< 10 cm`: Red blink, Servo sweeps `0° <-> 180°` (`±10°/pass`)<br>`10–20 cm`: Yellow blink, Servo `180°`<br>`20–30 cm`: LEDs OFF, Servo `90°`<br>`>= 30 cm`: Green ON, Servo `90°` |

---

## 2. HC-SR04 Acoustic Time-of-Flight Sequence

The `HC-SR04` ultrasonic sensor determines target distance by emitting an 8-cycle ultrasonic burst at $40\text{ kHz}$ upon receiving a $10\ \mu\text{s}$ logic-high pulse on `TRIG` (`D12`). The `ECHO` pin (`D13`) asserts `HIGH` for the round-trip acoustic propagation duration $t_{\text{us}}$, which is converted to one-way centimeters using the speed of sound in air ($v_s \approx 340\text{ m/s} = 0.034\text{ cm/}\mu\text{s}$):

$$d_{\text{cm}} = \frac{t_{\text{us}} \times 0.034\text{ cm/}\mu\text{s}}{2}$$

```mermaid
sequenceDiagram
    autonumber
    participant MCU as Arduino Uno (ATmega328P)
    participant TRIG as HC-SR04 TRIG (Pin 12)
    participant TX as 40 kHz Piezo Transmitter
    participant OBJ as Target Surface
    participant ECHO as HC-SR04 ECHO (Pin 13)
    participant ACT as LEDs (D2-D4) & Servo (D9)

    Note over MCU,TRIG: Pre-trigger stabilization
    MCU->>TRIG: digitalWrite(12, LOW) for 2 us
    MCU->>TRIG: digitalWrite(12, HIGH) for 10 us
    MCU->>TRIG: digitalWrite(12, LOW)

    Note over TRIG,TX: Internal ASIC initiates sonic burst
    TRIG->>TX: Emit 8-cycle @ 40 kHz ultrasonic burst (200 us)
    TX->>ECHO: Assert ECHO HIGH (Start Time-of-Flight timer)
    MCU->>ECHO: pulseIn(13, HIGH) begins measuring duration (us)

    TX->>OBJ: Acoustic wave propagates forward (d cm)
    OBJ-->>ECHO: Reflected acoustic wavefront returns (d cm)
    ECHO->>MCU: Assert ECHO LOW (t_us = round-trip duration)

    Note over MCU: Compute Distance:<br/>distance_cm = (duration * 0.034) / 2<br/>Update blinkState if (millis() - lastBlinkTime >= 300 ms)

    alt distance < 10.0 cm (Critical Proximity Zone)
        MCU->>ACT: Red LED (D2) = blinkState
        MCU->>ACT: Servo (D9) -> 30° [triggers.ino] OR Sweep 0°..180° ±10° [servo_led.ino]
    else 10.0 cm <= distance < 20.0 cm (Warning Zone)
        MCU->>ACT: Yellow LED (D3) = blinkState
        MCU->>ACT: Servo (D9) -> 90° [triggers.ino] OR 180° [servo_led.ino]
    else 20.0 cm <= distance < 30.0 cm (Transition Deadband)
        MCU->>ACT: All LEDs (D2, D3, D4) = LOW
        MCU->>ACT: Servo (D9) -> Hold 90°
    else distance >= 30.0 cm (Safe / Clear Zone)
        MCU->>ACT: Green LED (D4) = HIGH (Steady)
        MCU->>ACT: Servo (D9) -> Hold 90°
    end

    Note over MCU: delay(450 ms) before next acoustic ping
```

---

## 3. Multi-Zone Ultrasonic Decision & Actuation Flowchart

```mermaid
flowchart TD
    Start(["loop() Iteration Start"]) --> Trig["Generate Trigger Pulse on D12:<br/>LOW (2 µs) → HIGH (10 µs) → LOW"]
    Trig --> Echo["Measure Echo Pulse Width on D13:<br/>duration = pulseIn(13, HIGH)"]
    Echo --> Calc["Convert Time-of-Flight to cm:<br/>distance = (duration × 0.034) / 2"]
    Calc --> SerialOut["Serial.print(distance, ' cm') @ 9600 baud"]
    SerialOut --> BlinkCheck{"millis() - lastBlinkTime<br/>>= 300 ms?"}

    BlinkCheck -- Yes --> ToggleBlink["lastBlinkTime = now<br/>blinkState = !blinkState"]
    BlinkCheck -- No --> ClearLEDs
    ToggleBlink --> ClearLEDs["Clear All LEDs:<br/>digitalWrite(D2, LOW)<br/>digitalWrite(D3, LOW)<br/>digitalWrite(D4, LOW)"]

    ClearLEDs --> Zone1{"distance < 10.0 cm?"}
    Zone1 -- Yes --> ActZone1["Zone 1 (Critical < 10 cm):<br/>• Red LED (D2) = blinkState<br/>• triggers.ino: myservo.write(30°)<br/>• servo_led.ino: sweepAngle ±10° (0°↔180°)<br/>• WIRING.md (≤100 mm): Pin D3 HIGH"]

    Zone1 -- No --> Zone2{"distance < 20.0 cm?"}
    Zone2 -- Yes --> ActZone2["Zone 2 (Warning 10–20 cm):<br/>• Yellow LED (D3) = blinkState<br/>• triggers.ino: myservo.write(90°)<br/>• servo_led.ino: myservo.write(180°)<br/>• WIRING.md (≤200 mm): Pins D3, D5 HIGH"]

    Zone2 -- No --> Zone4{"distance >= 30.0 cm?"}
    Zone4 -- Yes --> ActZone4["Zone 4 (Safe ≥ 30 cm):<br/>• Green LED (D4) = HIGH (Steady)<br/>• Both sketches: myservo.write(90°)<br/>• WIRING.md (>300 mm): Pins D3, D5, D6 LOW"]

    Zone4 -- No --> ActZone3["Zone 3 (Deadband 20–30 cm):<br/>• All LEDs (D2, D3, D4) remain LOW<br/>• Both sketches: myservo.write(90°)<br/>• WIRING.md (≤300 mm): Pins D3, D5, D6 HIGH"]

    ActZone1 --> LoopDelay["delay(450 ms)"]
    ActZone2 --> LoopDelay
    ActZone3 --> LoopDelay
    ActZone4 --> LoopDelay
    LoopDelay --> Start
```

---

## 4. Non-Blocking Stepper & Multiplexed 7-Segment Display Architecture (`linear_distance_display.ino`)

```mermaid
flowchart TD
    LoopStart(["loop() Entry (Runs at >1 kHz)"]) --> Refresh["refreshDisplay():<br/>1. Blank digitPins D5–D8 LOW<br/>2. Lookup SEGMENT_TABLE[digits[currentDigit]]<br/>3. shiftOut(D3, D4, MSBFIRST, pattern) + Latch D2<br/>4. Enable digitPins[currentDigit] HIGH<br/>5. currentDigit = (currentDigit + 1) % 4"]

    Refresh --> CheckPause{"pausing == true?"}
    CheckPause -- Yes --> CheckPauseDone{"millis() - pauseStart<br/>>= 2000 ms?"}
    CheckPauseDone -- No --> LoopStart
    CheckPauseDone -- Yes --> ResumeMove["pausing = false<br/>direction_rotation = -direction_rotation<br/>turnCounter = 0, stepCounter = 0<br/>computeDistance() & extractDigits()"]
    ResumeMove --> LoopStart

    CheckPause -- No --> CheckStepTimer{"millis() - lastStepTime<br/>>= 10 ms?"}
    CheckStepTimer -- No --> LoopStart
    CheckStepTimer -- Yes --> StepMotor["lastStepTime = millis()<br/>phase = stepCounter % 4<br/>If direction_rotation == -1: phase = (3 - phase) % 4<br/>Energize single coil D9 / D10 / D11 / D12<br/>stepCounter++"]

    StepMotor --> CalcDist["computeDistance() & extractDigits():<br/>STEPS_TO_MM = (2π × 50.0) / 2048 ≈ 0.1534 mm/step<br/>If CW (+1): distance_mm = stepCounter × STEPS_TO_MM<br/>If CCW (-1): distance_mm = 628 - (stepCounter × STEPS_TO_MM)<br/>Clamp [0, 628] → Split into digits[0..3]"]

    CalcDist --> RevCheck{"stepCounter % 2048 == 0?"}
    RevCheck -- Yes --> IncRev["turnCounter++<br/>Serial.println('Rotation N — distance: X mm')"]
    RevCheck -- No --> StopCheck{"turnCounter >= 2?"}
    IncRev --> StopCheck

    StopCheck -- No --> LoopStart
    StopCheck -- Yes --> EnterPause["De-energize Coils (D9–D12 LOW)<br/>Serial.println('Reached 628/0 mm — pausing 2 s')<br/>pausing = true, pauseStart = millis()"]
    EnterPause --> LoopStart
```
