import {
  BarChart,
  Button,
  Callout,
  Card,
  CardBody,
  CardHeader,
  Code,
  CollapsibleSection,
  Divider,
  Grid,
  H1,
  H2,
  H3,
  LineChart,
  Pill,
  Row,
  Select,
  Spacer,
  Stack,
  Stat,
  Swatch,
  Table,
  Text,
  Toggle,
  UsageBar,
  useCanvasState,
  useHostTheme,
  useMemo,
} from "cursor/canvas";

type TabId = "overview" | "final-project" | "robotic-arm" | "labs";

interface PinRow {
  pin: string;
  avrPort: string;
  timerOrAdc: string;
  labsUsage: string;
  roboticArmUsage: string;
  finalProjectUsage: string;
  appFrameworkUsage: string;
  conflictNote: string;
  domainTags: string[];
}

const PIN_MATRIX: PinRow[] = [
  {
    pin: "D0 (RX)",
    avrPort: "PD0",
    timerOrAdc: "USART RX",
    labsUsage: "UART Serial Debug (9600 baud)",
    roboticArmUsage: "UART Serial Telemetry (9600/115200)",
    finalProjectUsage: "Serial Command CLI ('t','a','s','r')",
    appFrameworkUsage: "JSON Event Frame RX (115200 baud)",
    conflictNote: "Disconnect external jumpers during STK500 upload",
    domainTags: ["serial"],
  },
  {
    pin: "D1 (TX)",
    avrPort: "PD1",
    timerOrAdc: "USART TX",
    labsUsage: "UART Serial Debug (9600 baud)",
    roboticArmUsage: "CSV/JSON Joint Angle Stream",
    finalProjectUsage: "Audit & Swap-Repair Log Output",
    appFrameworkUsage: "JSON Telemetry Stream -> Python Bridge",
    conflictNote: "Shared with USB-UART bridge (ATmega16U2)",
    domainTags: ["serial"],
  },
  {
    pin: "D2",
    avrPort: "PD2",
    timerOrAdc: "INT0",
    labsUsage: "74HC595 LATCH (RCLK) / Button Input",
    roboticArmUsage: "Emergency Stop / Mode Button (INPUT_PULLUP)",
    finalProjectUsage: "74HC595 LATCH (RCLK) for 7-Segment",
    appFrameworkUsage: "HC-SR04 TRIG Output (10 us pulse)",
    conflictNote: "Clean digital I/O",
    domainTags: ["display", "sonar"],
  },
  {
    pin: "D3 (~)",
    avrPort: "PD3",
    timerOrAdc: "OC2B (Timer2)",
    labsUsage: "74HC595 DATA (SER) / KYLEauto Base Servo",
    roboticArmUsage: "Base/Waist Servo (Moved from D9 to avoid Timer1)",
    finalProjectUsage: "74HC595 DATA (SER) Serial Bitstream",
    appFrameworkUsage: "HC-SR04 ECHO Input (pulseIn timeout 25 ms)",
    conflictNote: "Timer2 PWM disabled when Servo library active on >12 servos",
    domainTags: ["servo", "display", "sonar"],
  },
  {
    pin: "D4",
    avrPort: "PD4",
    timerOrAdc: "GPIO",
    labsUsage: "74HC595 CLK (SRCLK) / Seg C",
    roboticArmUsage: "HC-SR04 TRIG Output (Gen 3/4 Pick & Place)",
    finalProjectUsage: "74HC595 CLK (SRCLK) Shift Clock",
    appFrameworkUsage: "74HC595 LATCH (RCLK) Status Display",
    conflictNote: "De-conflicted from Servo D6 in App Framework",
    domainTags: ["display", "sonar"],
  },
  {
    pin: "D5 (~)",
    avrPort: "PD5",
    timerOrAdc: "OC0B (Timer0)",
    labsUsage: "Digit 1 Select / KYLEauto Shoulder Servo",
    roboticArmUsage: "Shoulder / Lift Servo (544-2400 us)",
    finalProjectUsage: "Elbow / Base Servo (0-180 deg)",
    appFrameworkUsage: "Base Servo (Pose: 20 deg Pick, 70 deg Sensor)",
    conflictNote: "Timer0 shared with millis() / delay() — hardware PWM safe",
    domainTags: ["servo", "display"],
  },
  {
    pin: "D6 (~)",
    avrPort: "PD6",
    timerOrAdc: "OC0A (Timer0)",
    labsUsage: "Digit 2 Select / KYLEauto Elbow Servo",
    roboticArmUsage: "Elbow / Reach Servo (20-160 deg)",
    finalProjectUsage: "Forearm / Lift Servo (45-170 deg)",
    appFrameworkUsage: "Shoulder Servo (De-conflicted from HC-SR04 TRIG)",
    conflictNote: "Previously collided with TRIG in legacy draft",
    domainTags: ["servo", "display"],
  },
  {
    pin: "D7",
    avrPort: "PD7",
    timerOrAdc: "GPIO",
    labsUsage: "Digit 3 Select / Red LED Strobe",
    roboticArmUsage: "HC-SR04 ECHO Input (pulseIn)",
    finalProjectUsage: "RGB Color Sensor RED Emitter Strobe (300 ms)",
    appFrameworkUsage: "74HC595 DATA (SER) Status Display",
    conflictNote: "De-conflicted from Servo D9 in App Framework",
    domainTags: ["sensor", "display", "sonar"],
  },
  {
    pin: "D8",
    avrPort: "PB0",
    timerOrAdc: "ICP1",
    labsUsage: "Digit 4 Select / Green LED Strobe",
    roboticArmUsage: "Status Indicator LED",
    finalProjectUsage: "RGB Color Sensor GREEN Emitter Strobe (300 ms)",
    appFrameworkUsage: "74HC595 CLK (SRCLK) Status Display",
    conflictNote: "Clean GPIO",
    domainTags: ["sensor", "display"],
  },
  {
    pin: "D9 (~)",
    avrPort: "PB1",
    timerOrAdc: "OC1A (Timer1)",
    labsUsage: "Stepper IN1 / Servo Sweep / KYLEauto Gripper",
    roboticArmUsage: "Wrist / Forearm Servo (Timer1 16-bit ISR)",
    finalProjectUsage: "Wrist / Reach Servo (55-170 deg)",
    appFrameworkUsage: "Elbow Servo (De-conflicted from HC-SR04 ECHO)",
    conflictNote: "Servo.h hijacks Timer1; analogWrite() disabled on D9/D10",
    domainTags: ["servo", "stepper"],
  },
  {
    pin: "D10 (~)",
    avrPort: "PB2",
    timerOrAdc: "OC1B (Timer1)",
    labsUsage: "Stepper IN2 / PWM LED Control",
    roboticArmUsage: "Gripper / Claw Servo (Open 35 deg, Close 85 deg)",
    finalProjectUsage: "Hand / Gripper Servo (v2 Integrated)",
    appFrameworkUsage: "Gripper Servo (Open 170 deg, Close 115 deg)",
    conflictNote: "Timer1 OC1B analogWrite() unavailable when Servo.h active",
    domainTags: ["servo", "stepper", "pwm"],
  },
  {
    pin: "D11 (~)",
    avrPort: "PB3",
    timerOrAdc: "OC2A (Timer2)",
    labsUsage: "Stepper IN3 / Red-Blue Crossfade PWM",
    roboticArmUsage: "Auxiliary PWM LED Indicator",
    finalProjectUsage: "Hand / Gripper Servo (testfinal_code1 variant)",
    appFrameworkUsage: "RGB Sensor Red/Green Strobe Multiplex",
    conflictNote: "Hardware PWM via Timer2 (490 Hz)",
    domainTags: ["servo", "stepper", "pwm", "sensor"],
  },
  {
    pin: "D12",
    avrPort: "PB4",
    timerOrAdc: "MISO",
    labsUsage: "Stepper IN4 / Blue LED Strobe / HC-SR04 TRIG",
    roboticArmUsage: "Calibration Mode Jumper",
    finalProjectUsage: "RGB Color Sensor BLUE Emitter Strobe (300 ms)",
    appFrameworkUsage: "RGB Sensor Blue Strobe",
    conflictNote: "Clean GPIO",
    domainTags: ["stepper", "sensor", "sonar"],
  },
  {
    pin: "D13",
    avrPort: "PB5",
    timerOrAdc: "SCK / LED",
    labsUsage: "Onboard Fault / Comparator Threshold LED",
    roboticArmUsage: "Heartbeat / Fault Blink Indicator",
    finalProjectUsage: "Calibration & Sort Complete Indicator",
    appFrameworkUsage: "Watchdog Status LED",
    conflictNote: "Driven during bootloader reset",
    domainTags: ["pwm", "sensor"],
  },
  {
    pin: "A0",
    avrPort: "PC0",
    timerOrAdc: "ADC0 (10-bit)",
    labsUsage: "Potentiometer Voltage Divider (4.00V = ADC 819)",
    roboticArmUsage: "Base Potentiometer (stableRead + EMA alpha=0.15)",
    finalProjectUsage: "Holder Slot 0 Presence Photoresistor (>500 = empty)",
    appFrameworkUsage: "Holder Slot 0 Presence Sensor",
    conflictNote: "Shared SAR ADC mux; requires dummy read between channels",
    domainTags: ["adc", "sensor"],
  },
  {
    pin: "A1",
    avrPort: "PC1",
    timerOrAdc: "ADC1 (10-bit)",
    labsUsage: "Secondary Analog Sensor Input",
    roboticArmUsage: "Shoulder Potentiometer (Deadband [340..680])",
    finalProjectUsage: "Holder Slot 1 Presence Photoresistor (>500 = empty)",
    appFrameworkUsage: "Holder Slot 1 Presence Sensor",
    conflictNote: "Shared SAR ADC mux",
    domainTags: ["adc", "sensor"],
  },
  {
    pin: "A2",
    avrPort: "PC2",
    timerOrAdc: "ADC2 (10-bit)",
    labsUsage: "Light Sensor / Voltage Reference",
    roboticArmUsage: "Elbow Potentiometer (Slew limit 2 deg/tick)",
    finalProjectUsage: "Holder Slot 2 Presence Photoresistor (>500 = empty)",
    appFrameworkUsage: "Holder Slot 2 Presence Sensor",
    conflictNote: "Shared SAR ADC mux",
    domainTags: ["adc", "sensor"],
  },
  {
    pin: "A3",
    avrPort: "PC3",
    timerOrAdc: "ADC3 (10-bit)",
    labsUsage: "Optical Color Chamber CdS Photoresistor",
    roboticArmUsage: "Gripper Potentiometer",
    finalProjectUsage: "Color Chamber Photoresistor (10x 5ms avg per channel)",
    appFrameworkUsage: "Optical Color Chamber ADC Input",
    conflictNote: "Primary reflectance channel across all color-sort sketches",
    domainTags: ["adc", "sensor"],
  },
  {
    pin: "A4",
    avrPort: "PC4",
    timerOrAdc: "ADC4 / SDA",
    labsUsage: "Unused / I2C SDA",
    roboticArmUsage: "Optional I2C IMU / OLED SDA",
    finalProjectUsage: "Holder Slot 3 Presence Photoresistor (>500 = empty)",
    appFrameworkUsage: "Holder Slot 3 Presence Sensor",
    conflictNote: "Cannot use I2C simultaneously with Slot 3 analog sense",
    domainTags: ["adc", "sensor"],
  },
  {
    pin: "A5",
    avrPort: "PC5",
    timerOrAdc: "ADC5 / SCL",
    labsUsage: "Unused / I2C SCL",
    roboticArmUsage: "Optional I2C IMU / OLED SCL",
    finalProjectUsage: "Dispenser Optical Gate / Spare ADC",
    appFrameworkUsage: "Spare Telemetry Analog Channel",
    conflictNote: "Clean analog input",
    domainTags: ["adc"],
  },
];

interface IkPreset {
  id: string;
  label: string;
  xMm: number;
  yMm: number;
  zMm: number;
  gripDeg: number;
  description: string;
}

const IK_PRESETS: IkPreset[] = [
  {
    id: "sonar-pick",
    label: "Ultrasonic Target Pick (r=130 mm, z=15 mm)",
    xMm: 130,
    yMm: 0,
    zMm: 15,
    gripDeg: 85,
    description: "Nominal object acquisition pose inside 4-15 cm ultrasonic lock zone",
  },
  {
    id: "sensor-pad",
    label: "Optical Sensor Chamber (r=115 mm, z=42 mm)",
    xMm: 81,
    yMm: 81,
    zMm: 42,
    gripDeg: 35,
    description: "45 deg base yaw alignment over the baffled RGB photoresistor well",
  },
  {
    id: "carry-high",
    label: "Transit Clearance Arc (r=95 mm, z=135 mm)",
    xMm: 67,
    yMm: 67,
    zMm: 135,
    gripDeg: 85,
    description: "Elevated transit waypoint clearing all 4 holder slot dividers",
  },
  {
    id: "slot-drop",
    label: "Holder Slot 2 Drop (r=145 mm, z=38 mm)",
    xMm: -72,
    yMm: 125,
    zMm: 38,
    gripDeg: 35,
    description: "120 deg base rotation placement into Red target slot",
  },
  {
    id: "singularity-test",
    label: "Outer Boundary Test (r=168 mm, z=55 mm)",
    xMm: 168,
    yMm: 0,
    zMm: 55,
    gripDeg: 35,
    description: "Near D_max = 171 mm outer reach envelope boundary",
  },
];

interface SevenSegGlyph {
  charKey: string;
  label: string;
  hexMask: string;
  segments: [number, number, number, number, number, number, number]; // A,B,C,D,E,F,G
  meaning: string;
}

const SEVEN_SEG_GLYPHS: SevenSegGlyph[] = [
  { charKey: "0", label: "Digit 0", hexMask: "0x3F", segments: [1, 1, 1, 1, 1, 1, 0], meaning: "Numeric 0 / Boot Counter" },
  { charKey: "1", label: "Digit 1", hexMask: "0x06", segments: [0, 1, 1, 0, 0, 0, 0], meaning: "Numeric 1 / Lab 1 Index" },
  { charKey: "2", label: "Digit 2", hexMask: "0x5B", segments: [1, 1, 0, 1, 1, 0, 1], meaning: "Numeric 2 / Lab 2 Index" },
  { charKey: "3", label: "Digit 3", hexMask: "0x4F", segments: [1, 1, 1, 1, 0, 0, 1], meaning: "Numeric 3 / Stop Turn Count" },
  { charKey: "4", label: "Digit 4", hexMask: "0x66", segments: [0, 1, 1, 0, 0, 1, 1], meaning: "Numeric 4 / 4-Digit TDM" },
  { charKey: "Y", label: "Glyph 'Y' (Yellow)", hexMask: "0x6E", segments: [0, 1, 1, 1, 0, 1, 1], meaning: "Color Class 0: Yellow Ball -> Slot 0 (110 deg)" },
  { charKey: "G", label: "Glyph 'G' (Green)", hexMask: "0x3D", segments: [1, 0, 1, 1, 1, 1, 0], meaning: "Color Class 1: Green Ball -> Slot 1 (130 deg)" },
  { charKey: "r", label: "Glyph 'r' (Red)", hexMask: "0x50", segments: [0, 0, 0, 0, 1, 0, 1], meaning: "Color Class 2: Red Ball -> Slot 2 (150 deg)" },
  { charKey: "b", label: "Glyph 'b' (Blue)", hexMask: "0x7C", segments: [0, 0, 1, 1, 1, 1, 1], meaning: "Color Class 3: Blue Ball -> Slot 3 (170 deg)" },
  { charKey: "-", label: "Glyph '-' (No Ball)", hexMask: "0x40", segments: [0, 0, 0, 0, 0, 0, 1], meaning: "Color Class 4: Empty Chamber / Unclassified" },
];

function solvePlanarIk(xMm: number, yMm: number, zMm: number) {
  const L1 = 100;
  const Leff = 80;
  const z0 = 50;
  const dMin = 22;
  const dMax = 171;

  const r = Math.sqrt(xMm * xMm + yMm * yMm);
  const dz = zMm - z0;
  const D = Math.sqrt(r * r + dz * dz);
  const reachable = D >= dMin && D <= dMax;
  const clampedD = Math.max(dMin, Math.min(dMax, D));

  const baseDeg = Math.round(((Math.atan2(yMm, xMm) * 180) / Math.PI + 360) % 180);
  const cosElbow = Math.max(-1, Math.min(1, (L1 * L1 + Leff * Leff - clampedD * clampedD) / (2 * L1 * Leff)));
  const elbowInternalRad = Math.acos(cosElbow);
  const alphaRad = Math.atan2(dz, r);
  const cosBeta = Math.max(-1, Math.min(1, (L1 * L1 + clampedD * clampedD - Leff * Leff) / (2 * L1 * clampedD)));
  const betaRad = Math.acos(cosBeta);

  const shoulderRad = alphaRad + betaRad;
  const shoulderDeg = Math.round((shoulderRad * 180) / Math.PI);
  const elbowDeg = Math.round((elbowInternalRad * 180) / Math.PI);

  const elbowR = L1 * Math.cos(shoulderRad);
  const elbowZ = z0 + L1 * Math.sin(shoulderRad);
  const tipAngleRad = shoulderRad - (Math.PI - elbowInternalRad);
  const tipR = elbowR + Leff * Math.cos(tipAngleRad);
  const tipZ = elbowZ + Leff * Math.sin(tipAngleRad);

  return {
    r: Math.round(r * 10) / 10,
    dz: Math.round(dz * 10) / 10,
    D: Math.round(D * 10) / 10,
    reachable,
    baseDeg,
    shoulderDeg,
    elbowDeg,
    elbowR,
    elbowZ,
    tipR,
    tipZ,
  };
}

function SevenSegmentSvg({ segments }: { segments: [number, number, number, number, number, number, number] }) {
  const theme = useHostTheme();
  const onColor = theme.accent.primary;
  const offColor = theme.fill.secondary;

  return (
    <svg width={96} height={140} viewBox="0 0 96 140" style={{ display: "block" }}>
      <rect x={4} y={4} width={88} height={132} rx={8} fill={theme.bg.elevated} stroke={theme.stroke.secondary} strokeWidth={1} />
      {/* Segment A */}
      <rect x={24} y={16} width={48} height={10} rx={4} fill={segments[0] ? onColor : offColor} />
      {/* Segment B */}
      <rect x={72} y={26} width={10} height={40} rx={4} fill={segments[1] ? onColor : offColor} />
      {/* Segment C */}
      <rect x={72} y={74} width={10} height={40} rx={4} fill={segments[2] ? onColor : offColor} />
      {/* Segment D */}
      <rect x={24} y={114} width={48} height={10} rx={4} fill={segments[3] ? onColor : offColor} />
      {/* Segment E */}
      <rect x={14} y={74} width={10} height={40} rx={4} fill={segments[4] ? onColor : offColor} />
      {/* Segment F */}
      <rect x={14} y={26} width={10} height={40} rx={4} fill={segments[5] ? onColor : offColor} />
      {/* Segment G */}
      <rect x={24} y={65} width={48} height={10} rx={4} fill={segments[6] ? onColor : offColor} />
    </svg>
  );
}

function IkPlanarDiagram({
  elbowR,
  elbowZ,
  tipR,
  tipZ,
  targetR,
  targetZ,
  reachable,
}: {
  elbowR: number;
  elbowZ: number;
  tipR: number;
  tipZ: number;
  targetR: number;
  targetZ: number;
  reachable: boolean;
}) {
  const theme = useHostTheme();
  const originX = 48;
  const originY = 175;
  const scale = 1.05;

  const shoulderX = originX;
  const shoulderY = originY - 50 * scale;
  const elbowX = originX + elbowR * scale;
  const elbowY = originY - elbowZ * scale;
  const tipX = originX + tipR * scale;
  const tipY = originY - tipZ * scale;
  const targX = originX + targetR * scale;
  const targY = originY - targetZ * scale;

  return (
    <svg width="100%" height={220} viewBox="0 0 320 220" style={{ display: "block" }}>
      <rect x={1} y={1} width={318} height={218} rx={6} fill={theme.bg.elevated} stroke={theme.stroke.tertiary} strokeWidth={1} />
      {/* Ground line */}
      <line x1={20} y1={originY} x2={300} y2={originY} stroke={theme.stroke.primary} strokeWidth={1.5} />
      {/* Reachable envelope arcs (D_max = 171 mm, D_min = 22 mm around shoulder) */}
      <circle
        cx={shoulderX}
        cy={shoulderY}
        r={171 * scale}
        fill="none"
        stroke={theme.stroke.secondary}
        strokeDasharray="4 4"
        strokeWidth={1}
      />
      <circle
        cx={shoulderX}
        cy={shoulderY}
        r={22 * scale}
        fill="none"
        stroke={theme.stroke.secondary}
        strokeDasharray="2 3"
        strokeWidth={1}
      />
      {/* Pedestal z0 = 50 mm */}
      <line x1={originX} y1={originY} x2={shoulderX} y2={shoulderY} stroke={theme.text.secondary} strokeWidth={5} strokeLinecap="round" />
      {/* Link L1 = 100 mm */}
      <line x1={shoulderX} y1={shoulderY} x2={elbowX} y2={elbowY} stroke={theme.accent.primary} strokeWidth={5} strokeLinecap="round" />
      {/* Link L2,eff = 80 mm */}
      <line x1={elbowX} y1={elbowY} x2={tipX} y2={tipY} stroke={theme.category.green} strokeWidth={4} strokeLinecap="round" />
      {/* Joints */}
      <circle cx={shoulderX} cy={shoulderY} r={5} fill={theme.text.primary} />
      <circle cx={elbowX} cy={elbowY} r={4.5} fill={theme.text.primary} />
      <circle cx={tipX} cy={tipY} r={4.5} fill={reachable ? theme.category.green : theme.category.red} />
      {/* Requested Target */}
      <circle
        cx={targX}
        cy={targY}
        r={6}
        fill="none"
        stroke={reachable ? theme.category.cyan : theme.category.red}
        strokeWidth={2}
      />
      {/* Labels */}
      <text x={originX + 8} y={originY - 18} fill={theme.text.tertiary} fontSize={10}>
        z0=50mm
      </text>
      <text x={180} y={24} fill={theme.text.secondary} fontSize={10}>
        Outer Envelope D_max=171mm
      </text>
      <text x={180} y={38} fill={theme.text.tertiary} fontSize={10}>
        Inner Dead-Zone D_min=22mm
      </text>
    </svg>
  );
}

export default function IntroToMechDesignVisualsCanvas() {
  const theme = useHostTheme();
  const [activeTab, setActiveTab] = useCanvasState<TabId>("activeTab", "overview");
  const [pinFilter, setPinFilter] = useCanvasState<string>("pinFilter", "all");
  const [targetSequence, setTargetSequence] = useCanvasState<string>("targetSequence", "YGRB");
  const [selectedIkPreset, setSelectedIkPreset] = useCanvasState<string>("selectedIkPreset", "sonar-pick");
  const [selectedGlyphKey, setSelectedGlyphKey] = useCanvasState<string>("selectedGlyphKey", "Y");
  const [showSmoothedOnly, setShowSmoothedOnly] = useCanvasState<boolean>("showSmoothedOnly", false);

  const filteredPins = useMemo(() => {
    if (pinFilter === "all") return PIN_MATRIX;
    return PIN_MATRIX.filter((row) => row.domainTags.includes(pinFilter));
  }, [pinFilter]);

  const activePreset = useMemo(() => {
    return IK_PRESETS.find((p) => p.id === selectedIkPreset) ?? IK_PRESETS[0];
  }, [selectedIkPreset]);

  const ikSolution = useMemo(() => {
    return solvePlanarIk(activePreset.xMm, activePreset.yMm, activePreset.zMm);
  }, [activePreset]);

  const activeGlyph = useMemo(() => {
    return SEVEN_SEG_GLYPHS.find((g) => g.charKey === selectedGlyphKey) ?? SEVEN_SEG_GLYPHS[5];
  }, [selectedGlyphKey]);

  const swapRepairPlan = useMemo(() => {
    const initialSlots = ["B", "Y", "R", "G"];
    const targetSlots = targetSequence.split("");
    const steps: string[][] = [];
    const working = [...initialSlots];
    let stepNum = 1;

    for (let i = 0; i < 4; i++) {
      const desired = targetSlots[i] ?? "Y";
      if (working[i] === desired) {
        steps.push([
          `Slot ${i} (${110 + i * 20} deg)`,
          working[i],
          desired,
          "MATCH — No mechanical motion required",
          "0.0 s",
        ]);
      } else {
        const donorIdx = working.findIndex((c, idx) => idx > i && c === desired);
        if (donorIdx !== -1) {
          const displaced = working[i];
          working[donorIdx] = displaced;
          working[i] = desired;
          steps.push([
            `Swap #${stepNum++}: Slot ${i} <-> Slot ${donorIdx}`,
            `${displaced} / ${desired}`,
            `${desired} in Slot ${i}`,
            `4-Step Dance via Sensor Pad (70 deg): Slot ${i} -> Sensor -> Slot ${donorIdx} -> Slot ${i}`,
            "11.4 s",
          ]);
        } else {
          working[i] = desired;
          steps.push([
            `Dispenser Fetch #${stepNum++} -> Slot ${i}`,
            "Dispenser (20 deg)",
            desired,
            `Dispenser Pick -> Sensor Pad Classify -> Place Slot ${i} (${110 + i * 20} deg)`,
            "6.8 s",
          ]);
        }
      }
    }
    return steps;
  }, [targetSequence]);

  return (
    <Stack gap={20} style={{ padding: 20, background: theme.bg.editor, color: theme.text.primary }}>
      {/* Top Header & Navigation */}
      <Stack gap={8}>
        <Row gap={12} align="center">
          <H1>Intro to Mechatronic Design — Interactive System Architecture & Signal Explorer</H1>
          <Spacer />
          <Pill active>ATmega328P @ 16 MHz</Pill>
        </Row>
        <Text tone="secondary">
          Interactive reference covering 85+ Arduino sketches, 14 engineering diagrams, 17 folder-level architecture specs, 4-DOF analytical inverse kinematics, and real-time sensor/actuator pipelines.
        </Text>
      </Stack>

      <Row gap={8} wrap>
        <Pill active={activeTab === "overview"} onClick={() => setActiveTab("overview")}>
          1. Architecture & ATmega328P Pin Matrix
        </Pill>
        <Pill active={activeTab === "final-project"} onClick={() => setActiveTab("final-project")}>
          2. Final Project: Ball-Sorting FSM & RGB Classifier
        </Pill>
        <Pill active={activeTab === "robotic-arm"} onClick={() => setActiveTab("robotic-arm")}>
          3. 4-DOF Robotic Arm IK & Jitter Filter
        </Pill>
        <Pill active={activeTab === "labs"} onClick={() => setActiveTab("labs")}>
          4. Mechatronics Labs: TDM, PWM, Sonar & Steppers
        </Pill>
      </Row>

      <Divider />

      {/* TAB 1: OVERVIEW & PIN MATRIX */}
      {activeTab === "overview" && (
        <Stack gap={20}>
          <Grid columns={4} gap={12}>
            <Stat value="85+" label="Verified .ino Sketches" tone="info" />
            <Stat value="14 PNGs" label="180 DPI Engineering Diagrams" tone="success" />
            <Stat value="17 Specs" label="Folder-Level DIAGRAMS.md" />
            <Stat value="20 Pins" label="De-Conflicted D0-D13 & A0-A5" tone="warning" />
          </Grid>

          <Grid columns="1fr 1fr" gap={16}>
            <Card>
              <CardHeader trailing={<Pill size="sm">85+ Sketches</Pill>}>
                Repository Sketch Distribution by Engineering Domain
              </CardHeader>
              <CardBody>
                <Stack gap={8}>
                  <BarChart
                    categories={["Core Labs (13)", "Robotic Arm (37)", "Final Project (22)", "App Framework (13)"]}
                    series={[
                      {
                        name: "Firmware & Software Artifacts",
                        data: [28, 37, 22, 13],
                      },
                    ]}
                    height={210}
                    showValues
                  />
                  <Text size="small" tone="tertiary">
                    Source: VISUAL_ARCHITECTURE_INDEX.md · Axis: Domain Category vs. Artifact Count (sketches/modules)
                  </Text>
                </Stack>
              </CardBody>
            </Card>

            <Card>
              <CardHeader trailing={<Pill size="sm">ATmega328P Hardware</Pill>}>
                Microcontroller Pin & Timer Budget Allocation
              </CardHeader>
              <CardBody>
                <Stack gap={14}>
                  <UsageBar
                    total={20}
                    topLeftLabel="ATmega328P I/O Pin Utilization (20 / 20 Pins Assigned)"
                    topRightLabel="14 Digital + 6 Analog"
                    segments={[
                      { id: "servos", value: 4, color: "blue" },
                      { id: "shift-reg", value: 3, color: "green" },
                      { id: "rgb-strobe", value: 3, color: "yellow" },
                      { id: "uart-led", value: 4, color: "purple" },
                      { id: "adc-sensors", value: 6, color: "orange" },
                    ]}
                  />
                  <Table
                    headers={["Hardware Peripheral", "ATmega328P Pins", "Subsystem Assignment & Timing Constraint"]}
                    rows={[
                      ["Timer0 (8-bit, 976 Hz)", "D5, D6", "millis()/delay() timebase + Elbow/Forearm Servo pulse generation"],
                      ["Timer1 (16-bit, 50 Hz)", "D9, D10", "Hijacked by Servo.h ISR; disables analogWrite() PWM on D9/D10"],
                      ["Timer2 (8-bit, 490 Hz)", "D3, D11", "Base Servo on D3 (relocated from D9) + Auxiliary PWM on D11"],
                      ["10-bit SAR ADC Mux", "A0-A5", "4x Holder Slot Photoresistors (A0,A1,A2,A4) + Color Chamber (A3)"],
                      ["EEPROM (1024 Bytes)", "Internal", "Magic 0xB011C0DE (v2): 7 calibrated poses + 5x3 RGB centroids"],
                    ]}
                  />
                </Stack>
              </CardBody>
            </Card>
          </Grid>

          <Callout tone="warning" title="Hardware Timer & Pin De-Confliction Resolution">
            In early iterations, <Code>HC-SR04</Code> ultrasonic pins (<Code>TRIG=D6, ECHO=D9</Code>) collided directly with Shoulder (<Code>D6</Code>) and Elbow (<Code>D9</Code>) servos, while attaching <Code>Servo.h</Code> disabled Timer1 PWM on <Code>D9/D10</Code>. In <Code>arm-handoff-controller.ino</Code> and <Code>Robotic_arm_no_jitters.ino</Code>, sonar moved to <Code>D2/D3</Code>, Base servo moved to <Code>D3</Code> (Timer2), and the 4-digit display compressed from 12 pins to 3 pins via <Code>74HC595</Code> (<Code>D2, D3, D4</Code>).
          </Callout>

          <Stack gap={10}>
            <Row gap={12} align="center">
              <H2>Cross-Project ATmega328P Pin Allocation Matrix (D0–D13, A0–A5)</H2>
              <Spacer />
              <Text size="small" tone="secondary">Filter by subsystem:</Text>
              <Select
                value={pinFilter}
                onChange={setPinFilter}
                options={[
                  { value: "all", label: "All 20 Pins (D0-D13, A0-A5)" },
                  { value: "servo", label: "Servo Actuators (D3, D5, D6, D9, D10, D11)" },
                  { value: "display", label: "74HC595 & 7-Segment TDM (D2-D8)" },
                  { value: "sensor", label: "RGB Color Chamber & Slot Sensors (D7, D8, D12, A0-A4)" },
                  { value: "sonar", label: "HC-SR04 Ultrasonic ToF (D2, D3, D4, D7, D12)" },
                  { value: "stepper", label: "28BYJ-48 / ULN2003 Stepper (D9-D12)" },
                  { value: "adc", label: "10-Bit SAR ADC Channels (A0-A5)" },
                ]}
              />
            </Row>

            <Table
              striped
              stickyHeader
              headers={[
                "Pin",
                "Port / Timer",
                "Labs (13 Folders)",
                "Robotic Arm (37 Sketches)",
                "Final Project Ball Sort",
                "App Dev Framework",
                "Hardware Note",
              ]}
              rows={filteredPins.map((r) => [
                <Code key={r.pin}>{r.pin}</Code>,
                `${r.avrPort} · ${r.timerOrAdc}`,
                r.labsUsage,
                r.roboticArmUsage,
                r.finalProjectUsage,
                r.appFrameworkUsage,
                r.conflictNote,
              ])}
            />
          </Stack>
        </Stack>
      )}

      {/* TAB 2: FINAL PROJECT BALL-SORTING FSM & RGB CLASSIFIER */}
      {activeTab === "final-project" && (
        <Stack gap={20}>
          <Grid columns={4} gap={12}>
            <Stat value="3 Phases" label="Audit -> Feasibility -> Swap-Repair" tone="info" />
            <Stat value="7 Stations" label="EEPROM-Calibrated Poses (0xB011C0DE)" tone="success" />
            <Stat value="3 Frames" label="REQUIRED_STABLE Debounce" />
            <Stat value="1.35 s" label="RGB Strobe + 30x ADC Scan Cycle" tone="warning" />
          </Grid>

          <Grid columns="1.2fr 1fr" gap={16}>
            <Stack gap={10}>
              <H2>4-DOF Servo Trajectory Profiles Across Sorting Stations</H2>
              <Text size="small" tone="secondary">
                Multi-axis joint angles (deg) across startup, dispenser pickup, optical sensor chamber, read backoff (+10 deg lift / -10 deg reach), and holder slots 0–3.
              </Text>
              <LineChart
                categories={[
                  "Boot",
                  "Home",
                  "Pick",
                  "Carry1",
                  "SensPlace",
                  "Backoff",
                  "ReGrab",
                  "Slot0(Y)",
                  "Slot1(G)",
                  "Slot2(R)",
                  "Slot3(B)",
                  "Reject",
                ]}
                series={[
                  { name: "Base / Elbow (D5)", data: [90, 0, 20, 20, 70, 70, 70, 110, 130, 150, 170, 0], tone: "info" },
                  { name: "Lift / Forearm (D6)", data: [90, 80, 45, 170, 45, 55, 45, 45, 45, 45, 45, 60], tone: "success" },
                  { name: "Reach / Wrist (D9)", data: [90, 55, 98, 170, 98, 88, 98, 98, 98, 98, 98, 80], tone: "warning" },
                  { name: "Gripper / Hand (D10)", data: [170, 170, 115, 115, 170, 170, 115, 170, 170, 170, 170, 170], tone: "danger" },
                ]}
                valueSuffix=" deg"
                height={240}
              />
              <Text size="small" tone="tertiary">
                Source: final-project/DIAGRAMS.md (arm_v4_holder.ino & arm_v5_holder.ino) · Y-Axis: Servo Command Angle (0-180 deg) · X-Axis: Sequential FSM Station
              </Text>
            </Stack>

            <Stack gap={10}>
              <H2>3D RGB Optical Reflectance Centroids (A3 ADC)</H2>
              <Text size="small" tone="secondary">
                Active sequential RGB strobe (G=D8, R=D7, B=D12; 300 ms ON / 100 ms OFF; 10x 5 ms ADC samples per channel) classified via squared 3D Euclidean distance: d^2 = (R - R_i)^2 + (G - G_i)^2 + (B - B_i)^2.
              </Text>
              <BarChart
                categories={["Yellow (Slot 0)", "Green (Slot 1)", "Red (Slot 2)", "Blue (Slot 3)", "Empty Chamber"]}
                series={[
                  { name: "Red Strobe ADC", data: [765, 480, 720, 410, 310], tone: "danger" },
                  { name: "Green Strobe ADC", data: [740, 690, 430, 495, 320], tone: "success" },
                  { name: "Blue Strobe ADC", data: [460, 450, 390, 675, 305], tone: "info" },
                ]}
                height={240}
                valueSuffix=" ADC"
              />
              <Text size="small" tone="tertiary">
                Source: final_project_final_code.ino EEPROM reference table saved[5][3] · Y-Axis: 10-bit ADC Reflectance (0-1023)
              </Text>
            </Stack>
          </Grid>

          <Card>
            <CardHeader trailing={<Pill size="sm">Phase 1-3 Execution Engine</Pill>}>
              Interactive 3-Phase Audit, Feasibility & 4-Step In-Place Swap-Repair Planner
            </CardHeader>
            <CardBody>
              <Stack gap={12}>
                <Row gap={12} align="center" wrap>
                  <Text weight="semibold">Initial Audited Holder Inventory (Slots 0..3):</Text>
                  <Code>[Slot 0: B, Slot 1: Y, Slot 2: R, Slot 3: G]</Code>
                  <Spacer />
                  <Text size="small" tone="secondary">Select Target Sequence (cmd 's'):</Text>
                  <Select
                    value={targetSequence}
                    onChange={setTargetSequence}
                    options={[
                      { value: "YGRB", label: "Target: YGRB (Canonical Order)" },
                      { value: "BRYG", label: "Target: BRYG (2-Slot Swap Only)" },
                      { value: "GYBR", label: "Target: GYBR (Full 4-Slot Permutation)" },
                      { value: "RGBY", label: "Target: RGBY (Cyclic Shift)" },
                    ]}
                  />
                </Row>

                <Table
                  headers={[
                    "Execution Operation",
                    "Source State",
                    "Target State",
                    "Physical Trajectory & Sensor Pad Staging",
                    "Cycle Time",
                  ]}
                  rows={swapRepairPlan}
                />
              </Stack>
            </CardBody>
          </Card>
        </Stack>
      )}

      {/* TAB 3: 4-DOF ROBOTIC ARM IK & ANTI-JITTER PIPELINE */}
      {activeTab === "robotic-arm" && (
        <Stack gap={20}>
          <Grid columns={4} gap={12}>
            <Stat value={`${ikSolution.D} mm`} label="3D Radial Distance D (22..171 mm)" tone={ikSolution.reachable ? "success" : "danger"} />
            <Stat value={`${ikSolution.baseDeg} deg`} label="Base Yaw theta_0 (D3)" tone="info" />
            <Stat value={`${ikSolution.shoulderDeg} deg`} label="Shoulder Pitch theta_1 (D5)" tone="warning" />
            <Stat value={`${ikSolution.elbowDeg} deg`} label="Elbow Interior theta_2 (D6)" />
          </Grid>

          <Grid columns="1.05fr 1.25fr" gap={16}>
            <Card>
              <CardHeader
                trailing={
                  <Pill size="sm" active={ikSolution.reachable}>
                    {ikSolution.reachable ? "INSIDE ENVELOPE" : "CLAMPED BOUNDARY"}
                  </Pill>
                }
              >
                Analytical 2-Link Planar IK + Base Rotation Solver (arm_kinematics.h)
              </CardHeader>
              <CardBody>
                <Stack gap={12}>
                  <Row gap={8} align="center">
                    <Text size="small" tone="secondary">Select 3D Target Waypoint:</Text>
                    <Spacer />
                    <Select
                      value={selectedIkPreset}
                      onChange={setSelectedIkPreset}
                      options={IK_PRESETS.map((p) => ({ value: p.id, label: p.label }))}
                    />
                  </Row>

                  <IkPlanarDiagram
                    elbowR={ikSolution.elbowR}
                    elbowZ={ikSolution.elbowZ}
                    tipR={ikSolution.tipR}
                    tipZ={ikSolution.tipZ}
                    targetR={ikSolution.r}
                    targetZ={ activePreset.zMm }
                    reachable={ikSolution.reachable}
                  />

                  <Text size="small" tone="secondary">
                    {activePreset.description} — Target: <Code>{`(${activePreset.xMm}, ${activePreset.yMm}, ${activePreset.zMm}) mm`}</Code> · Planar <Code>{`r = ${ikSolution.r} mm, dz = ${ikSolution.dz} mm`}</Code>
                  </Text>
                </Stack>
              </CardBody>
            </Card>

            <Stack gap={12}>
              <Row gap={12} align="center">
                <H2>Potentiometer Anti-Jitter Signal Conditioning Pipeline</H2>
                <Spacer />
                <Row gap={6} align="center">
                  <Text size="small" tone="secondary">Show Smoothed Output Only</Text>
                  <Toggle checked={showSmoothedOnly} onChange={setShowSmoothedOnly} />
                </Row>
              </Row>
              <Text size="small" tone="secondary">
                Comparison of raw multiplexed SAR ADC reads (crosstalk spikes + thermal noise) vs. <Code>stableRead()</Code> double-read + Exponential Moving Average (<Code>alpha = 0.15</Code>) + Slew-Rate Limiter (<Code>max 2 deg/tick</Code>).
              </Text>
              <LineChart
                categories={["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10", "t11"]}
                series={
                  showSmoothedOnly
                    ? [
                        {
                          name: "EMA + Slew-Rate Limited Output (deg)",
                          data: [45, 47, 49, 51, 53, 55, 57, 58, 59, 60, 60, 60],
                          tone: "success",
                        },
                      ]
                    : [
                        {
                          name: "Raw Single-Read ADC Mapped Angle (deg)",
                          data: [45, 58, 42, 63, 49, 68, 51, 59, 66, 54, 61, 59],
                          tone: "danger",
                        },
                        {
                          name: "After stableRead() Dummy Mux Flush (deg)",
                          data: [45, 49, 47, 54, 52, 58, 56, 59, 61, 59, 60, 60],
                          tone: "warning",
                        },
                        {
                          name: "Final EMA (alpha=0.15) + Slew-Limited Servo Cmd (deg)",
                          data: [45, 47, 49, 51, 53, 55, 57, 58, 59, 60, 60, 60],
                          tone: "success",
                        },
                      ]
                }
                beginAtZero={false}
                yMin={35}
                yMax={75}
                valueSuffix=" deg"
                height={215}
              />
              <Text size="small" tone="tertiary">
                Source: robotic-arm/Robotic_arm_no_jitters.ino & 05_polished_potentiometer.ino · Y-Axis: Joint Angle (deg) · X-Axis: 20 ms Control Loop Tick
              </Text>
            </Stack>
          </Grid>

          <Table
            headers={["Generation", "Representative Sketch", "Control Architecture", "Signal Conditioning & Hardware Fixes"]}
            rows={[
              ["Gen 1 — Direct Manual", "Robotic_arm_code.ino", "Direct analogRead -> map(0,1023,0,180) -> servo.write()", "Baseline; suffers from SAR ADC mux crosstalk and Timer1/D9 conflict"],
              ["Gen 2 — Anti-Jitter", "Robotic_arm_no_jitters.ino", "Double analogRead + EMA (alpha=0.08..0.30) + Deadband [340..680]", "Moved Base Servo from D9 to D3; added 2 deg/tick slew limiter"],
              ["Gen 3 — Autonomous FSM", "robotic_arm_fsm_complete_v2.ino", "Non-blocking 9-state millis() FSM + Median-of-3 Ultrasonic filter", "Eliminated blocking delay(); added ST_HALT emergency recovery"],
              ["Gen 4 — Analytical IK", "v4_ik_pick_and_place.ino", "Law of Cosines (L1=100mm, Leff=80mm, z0=50mm) + Reachability Clamp", "Full 3D (x,y,z) coordinate targeting with workspace envelope check"],
            ]}
          />
        </Stack>
      )}

      {/* TAB 4: MECHATRONICS LABS SIGNALS */}
      {activeTab === "labs" && (
        <Stack gap={20}>
          <Grid columns="1fr 1.3fr" gap={16}>
            <Card>
              <CardHeader trailing={<Pill size="sm">{activeGlyph.hexMask}</Pill>}>
                74HC595 Shift Register & 7-Segment Glyph Bitmask Explorer
              </CardHeader>
              <CardBody>
                <Stack gap={12}>
                  <Row gap={8} align="center">
                    <Text size="small" tone="secondary">Select 7-Segment Character:</Text>
                    <Spacer />
                    <Select
                      value={selectedGlyphKey}
                      onChange={setSelectedGlyphKey}
                      options={SEVEN_SEG_GLYPHS.map((g) => ({ value: g.charKey, label: `${g.label} (${g.hexMask})` }))}
                    />
                  </Row>

                  <Row gap={20} align="center">
                    <SevenSegmentSvg segments={activeGlyph.segments} />
                    <Stack gap={6}>
                      <Text weight="semibold">{activeGlyph.label}</Text>
                      <Text size="small" tone="secondary">{activeGlyph.meaning}</Text>
                      <Text size="small">
                        Shift Byte: <Code>{activeGlyph.hexMask}</Code> · Segments <Code>[A..G]</Code>:{" "}
                        <Code>{activeGlyph.segments.join(", ")}</Code>
                      </Text>
                      <Text size="small" tone="tertiary">
                        3-Wire Bus: LATCH=D2, DATA=D3, CLK=D4 (Compresses 12 GPIO pins to 7 pins for 4-digit TDM)
                      </Text>
                    </Stack>
                  </Row>
                </Stack>
              </CardBody>
            </Card>

            <Stack gap={10}>
              <H2>KYLEauto 10-Stage Autonomous Grab & Return Sequence (20.53 s)</H2>
              <Text size="small" tone="secondary">
                Multi-servo trajectory executed upon 4–7 cm ultrasonic target lock (1–3 cm close-proximity deadband rejection; hardware PWM migrated to D3, D5, D6, D9).
              </Text>
              <LineChart
                categories={[
                  "0:Scan",
                  "1:Lock",
                  "2:Open",
                  "3:Extend",
                  "4:Lower",
                  "5:Grip",
                  "6:Lift",
                  "7:YawRet",
                  "8:Release",
                  "9:Home",
                ]}
                series={[
                  { name: "Waist Yaw (D3)", data: [90, 65, 65, 65, 65, 65, 65, 145, 145, 90], tone: "info" },
                  { name: "Shoulder Lift (D5)", data: [90, 90, 90, 60, 42, 42, 115, 115, 85, 90], tone: "success" },
                  { name: "Elbow Reach (D6)", data: [90, 90, 90, 125, 140, 140, 80, 80, 105, 90], tone: "warning" },
                  { name: "Gripper Claw (D9)", data: [90, 90, 35, 35, 35, 120, 120, 120, 35, 90], tone: "danger" },
                ]}
                valueSuffix=" deg"
                height={215}
              />
              <Text size="small" tone="tertiary">
                Source: labs/KYLEauto/KYLEauto.ino & KYLEauto_root/KYLEauto.ino · Y-Axis: Servo Angle (deg) · X-Axis: Sequence Stage (Total = 20.53 s)
              </Text>
            </Stack>
          </Grid>

          <Grid columns="1fr 1fr" gap={16}>
            <Stack gap={8}>
              <H3>HC-SR04 Ultrasonic Spatial Trigger Zones & Linear Stepper Display</H3>
              <Table
                headers={["Distance Zone (d_cm)", "Echo Pulse Width (t_us)", "Servo & LED Actuator Response"]}
                rows={[
                  ["d < 10 cm (Zone 1)", "< 588 us", "Rapid Servo Sweep (0 <-> 180 deg) + High-Alert LED Strobe"],
                  ["10 <= d < 20 cm (Zone 2)", "588 - 1176 us", "Proportional Servo Angle (90 deg) + Medium PWM Brightness"],
                  ["20 <= d < 30 cm (Zone 3)", "1176 - 1765 us", "Low-Angle Standby (45 deg) + Dim PWM Indicator"],
                  ["d >= 30 cm (Zone 4)", ">= 1765 us", "Park Servo at 0 deg + Indicator OFF (Idle State)"],
                  ["Linear Display (r=50 mm)", "Stepper 0..4096 steps", "Computes arc length L = 2*pi*r*(steps/2048) -> 0000..0628 mm on 4-digit TDM"],
                ]}
              />
            </Stack>

            <Stack gap={8}>
              <H3>PWM Voltage Comparator (4.00V / ADC 819) & Stepper Coil Drive</H3>
              <Table
                headers={["Lab Subsystem", "Sketch File", "Key Threshold / Excitation Matrix"]}
                rows={[
                  ["Lab 1 — 4.00V Comparator", "mech_lab_final.ino", "V = ADC * (5.0 / 1023.0); triggers LED latch at V >= 4.00V (ADC >= 819)"],
                  ["Lab 2 — Ultrasonic Sweep", "mech_design_lab_2_pt2_final.ino", "Fixed invalid Servo::write(0,180) 2-arg call to sequential write(0)/write(180)"],
                  ["Lab 3 — 8-Step Half-Step", "mech_design_lab_3.ino", "8-state lookup table on D9-D12 (4096 half-steps/rev, smooth torque)"],
                  ["Lab 3 — Modulo Wave Drive", "mech_design_lab_3_forloop.ino", "Compact 4-step (i % 4) single-coil excitation (2048 steps/rev)"],
                  ["Lab 4 — 3-Rev Auto-Stop", "mech_lab_4_motor_rotation.ino", "Counts 2048 steps/rev; halts coil drive at stop_turn == 3 (1080 deg)"],
                ]}
              />
            </Stack>
          </Grid>

          <Stack gap={4}>
            <CollapsibleSection
              title="Complete Catalog of 14 Rendered Engineering Diagrams & 3 Live HTML Simulators"
              count={17}
              leading={<Swatch color="blue" />}
              trailing={<Text size="small" tone="tertiary">visuals/**</Text>}
            >
              <Table
                headers={["Category", "Artifact Path", "Technical Coverage"]}
                rows={[
                  ["Architecture", "visuals/architecture/repo_master_architecture_and_pin_matrix.png", "4-pillar taxonomy, sketch counts, ATmega328P timers, 20-pin matrix"],
                  ["Architecture", "visuals/architecture/arm_handoff_fullstack_architecture.png", "5-layer UART-to-React telemetry stack & 9-state deterministic FSM"],
                  ["Final Project", "visuals/final-project/final_project_fsm_architecture.png", "3-Phase Audit -> Feasibility -> 4-Step Swap-Repair FSM"],
                  ["Final Project", "visuals/final-project/final_project_servo_trajectories.png", "4-DOF servo angle profiles across all 10 sorting stations"],
                  ["Final Project", "visuals/final-project/final_project_color_sensor_pipeline.png", "Active RGB strobe timing, 3D Euclidean centroids, 3-frame debounce"],
                  ["Robotic Arm", "visuals/robotic-arm/robotic_arm_ik_geometry_workspace.png", "2-link Law of Cosines geometry & (r,z) workspace annulus (22-171 mm)"],
                  ["Robotic Arm", "visuals/robotic-arm/robotic_arm_jitter_suppression_pipeline.png", "stableRead() dummy mux flush + EMA filter + slew limiter"],
                  ["Robotic Arm", "visuals/robotic-arm/robotic_arm_fsm_pick_and_place_timeline.png", "9-state non-blocking ultrasonic pick-and-place timeline"],
                  ["Displays & LEDs", "visuals/labs-displays-leds/seven_segment_multiplexing_and_74hc595.png", "A-G bitmask table, 4-digit TDM strobe timing, 74HC595 3-wire bus"],
                  ["Displays & LEDs", "visuals/labs-displays-leds/pwm_led_waveforms_and_voltage_control.png", "25-100% PWM duty cycles, 4.00V comparator, triangular crossfade"],
                  ["Sensors & Motors", "visuals/labs-sensors-motors/ultrasonic_distance_zones_and_timing.png", "HC-SR04 40 kHz burst timing & 4-zone spatial trigger map"],
                  ["Sensors & Motors", "visuals/labs-sensors-motors/motor_and_stepper_control_profiles.png", "H-Bridge state table, +/-14.65 RPM profile, 8-phase vs 4-phase coils"],
                  ["Core & KYLEauto", "visuals/labs-core-kyleauto/core_labs_1_to_3_progression_and_signals.png", "Lab 1 comparator, Lab 2 Servo::write fix, Lab 3 lookup vs modulo loop"],
                  ["Core & KYLEauto", "visuals/labs-core-kyleauto/kyleauto_architecture_and_timeline.png", "Pin migration to D3/D5/D6/D9, curWr bug fix, 20.53 s 10-stage sequence"],
                  ["Live HTML", "visuals/live-html-visuals/final-project-ball-sort-live.html", "Interactive 3-Phase Ball-Sorting FSM & RGB Euclidean Classifier"],
                  ["Live HTML", "visuals/live-html-visuals/robotic-arm-ik-workspace-live.html", "Interactive 2-Link Planar IK + Base Yaw Workspace Simulator"],
                  ["Live HTML", "visuals/live-html-visuals/mechatronics-labs-live.html", "Interactive 7-Segment TDM, PWM Comparator, HC-SR04 & Stepper Simulator"],
                ]}
              />
            </CollapsibleSection>
          </Stack>
        </Stack>
      )}
    </Stack>
  );
}
