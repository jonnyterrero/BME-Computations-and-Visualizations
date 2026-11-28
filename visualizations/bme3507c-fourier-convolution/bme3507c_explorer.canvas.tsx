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
  useCanvasAction,
  useCanvasState,
  useHostTheme,
  useMemo,
  type CSSProperties,
} from "cursor/canvas";

const PI = Math.PI;

type TabId =
  | "sinusoids"
  | "pulses"
  | "threetone"
  | "convolution"
  | "quiz"
  | "biosignals";

interface TabSpec {
  readonly id: TabId;
  readonly label: string;
  readonly figureCode: string;
}

const TABS: readonly TabSpec[] = [
  { id: "sinusoids", label: "1. Sinusoid FTs", figureCode: "01a–01c" },
  { id: "pulses", label: "2. Pulses & Parseval", figureCode: "02, 04" },
  { id: "threetone", label: "3. Three-Tone FFT", figureCode: "03" },
  { id: "convolution", label: "4. Convolution", figureCode: "05–06" },
  { id: "quiz", label: "5. Signals & Quiz Matrices", figureCode: "07–08" },
  { id: "biosignals", label: "6. Biosignals & EMG", figureCode: "09–10" },
];

/* -------------------------------------------------------------------------- */
/* Reusable Scientific SVG Plotters (100% host-theme tokenized, zero hex)     */
/* -------------------------------------------------------------------------- */

interface ContinuousSeries {
  readonly name: string;
  readonly color: string;
  readonly dashed?: boolean;
  readonly points: ReadonlyArray<readonly [number, number | null]>;
}

interface ContinuousPlotProps {
  readonly title: string;
  readonly xLabel: string;
  readonly yLabel: string;
  readonly caption: string;
  readonly xDomain: readonly [number, number];
  readonly yDomain: readonly [number, number];
  readonly xTicks: readonly number[];
  readonly yTicks: readonly { readonly value: number; readonly label?: string }[];
  readonly series: readonly ContinuousSeries[];
  readonly vMarkers?: ReadonlyArray<{
    readonly x: number;
    readonly label: string;
    readonly color: string;
  }>;
  readonly pointMarkers?: ReadonlyArray<{
    readonly x: number;
    readonly y: number;
    readonly label: string;
    readonly color: string;
  }>;
  readonly height?: number;
}

function ContinuousSvgPlot({
  title,
  xLabel,
  yLabel,
  caption,
  xDomain,
  yDomain,
  xTicks,
  yTicks,
  series,
  vMarkers,
  pointMarkers,
  height = 236,
}: ContinuousPlotProps) {
  const theme = useHostTheme();
  const width = 680;
  const padL = 58;
  const padR = 22;
  const padT = 18;
  const padB = 42;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const mapX = (x: number) =>
    padL + ((x - xDomain[0]) / (xDomain[1] - xDomain[0])) * plotW;
  const mapY = (y: number) =>
    padT + (1 - (y - yDomain[0]) / (yDomain[1] - yDomain[0])) * plotH;

  const buildPath = (pts: ReadonlyArray<readonly [number, number | null]>) => {
    const cmds: string[] = [];
    let penDown = false;
    for (let i = 0; i < pts.length; i++) {
      const [xv, yv] = pts[i];
      if (yv === null || !Number.isFinite(yv)) {
        penDown = false;
        continue;
      }
      const sx = mapX(xv).toFixed(2);
      const sy = mapY(yv).toFixed(2);
      cmds.push(`${penDown ? "L" : "M"}${sx},${sy}`);
      penDown = true;
    }
    return cmds.join(" ");
  };

  const hasZeroY = yDomain[0] < 0 && yDomain[1] > 0;
  const hasZeroX = xDomain[0] < 0 && xDomain[1] > 0;

  return (
    <Stack gap={6}>
      <Row align="center" justify="space-between" wrap gap={8}>
        <Text weight="semibold">{title}</Text>
        {series.length > 1 && (
          <Row gap={14} align="center" wrap>
            {series.map((s) => (
              <Row key={s.name} gap={6} align="center">
                <svg width={18} height={8} viewBox="0 0 18 8">
                  <line
                    x1={0}
                    y1={4}
                    x2={18}
                    y2={4}
                    stroke={s.color}
                    strokeWidth={2}
                    strokeDasharray={s.dashed ? "4 3" : undefined}
                  />
                </svg>
                <Text size="small" tone="secondary" as="span">
                  {s.name}
                </Text>
              </Row>
            ))}
          </Row>
        )}
      </Row>

      <div
        style={{
          border: `1px solid ${theme.stroke.tertiary}`,
          borderRadius: theme.radius.md,
          background: theme.bg.editor,
          padding: "8px 10px 6px 6px",
        }}
      >
        <svg
          viewBox={`0 0 ${width} ${height}`}
          style={{ width: "100%", height: "auto", display: "block" }}
          role="img"
          aria-label={title}
        >
          {/* Horizontal gridlines & Y ticks */}
          {yTicks.map((yt) => {
            const py = mapY(yt.value);
            return (
              <g key={`yt-${yt.value}`}>
                <line
                  x1={padL}
                  y1={py}
                  x2={width - padR}
                  y2={py}
                  stroke={theme.stroke.tertiary}
                  strokeWidth={1}
                />
                <text
                  x={padL - 8}
                  y={py + 3.5}
                  textAnchor="end"
                  fontSize={10.5}
                  fill={theme.text.tertiary}
                >
                  {yt.label ?? String(yt.value)}
                </text>
              </g>
            );
          })}

          {/* Vertical gridlines & X ticks */}
          {xTicks.map((xt) => {
            const px = mapX(xt);
            return (
              <g key={`xt-${xt}`}>
                <line
                  x1={px}
                  y1={padT}
                  x2={px}
                  y2={padT + plotH}
                  stroke={theme.stroke.tertiary}
                  strokeWidth={1}
                />
                <text
                  x={px}
                  y={padT + plotH + 15}
                  textAnchor="middle"
                  fontSize={10.5}
                  fill={theme.text.tertiary}
                >
                  {Number.isInteger(xt) ? xt : Number(xt.toFixed(2))}
                </text>
              </g>
            );
          })}

          {/* Zero reference axes */}
          {hasZeroY && (
            <line
              x1={padL}
              y1={mapY(0)}
              x2={width - padR}
              y2={mapY(0)}
              stroke={theme.stroke.secondary}
              strokeWidth={1.1}
            />
          )}
          {hasZeroX && (
            <line
              x1={mapX(0)}
              y1={padT}
              x2={mapX(0)}
              y2={padT + plotH}
              stroke={theme.stroke.secondary}
              strokeWidth={1.1}
            />
          )}

          {/* Plot frame */}
          <rect
            x={padL}
            y={padT}
            width={plotW}
            height={plotH}
            fill="none"
            stroke={theme.stroke.secondary}
            strokeWidth={1}
          />

          {/* Vertical markers */}
          {vMarkers?.map((vm) => {
            const px = mapX(vm.x);
            return (
              <g key={`vm-${vm.x}-${vm.label}`}>
                <line
                  x1={px}
                  y1={padT}
                  x2={px}
                  y2={padT + plotH}
                  stroke={vm.color}
                  strokeWidth={1.2}
                  strokeDasharray="4 3"
                />
                <text
                  x={px + 5}
                  y={padT + 13}
                  fontSize={10}
                  fill={vm.color}
                >
                  {vm.label}
                </text>
              </g>
            );
          })}

          {/* Polylines */}
          {series.map((s) => (
            <path
              key={s.name}
              d={buildPath(s.points)}
              fill="none"
              stroke={s.color}
              strokeWidth={s.dashed ? 1.5 : 1.85}
              strokeDasharray={s.dashed ? "5 3.5" : undefined}
              strokeLinejoin="round"
            />
          ))}

          {/* Annotated points */}
          {pointMarkers?.map((pm) => {
            const px = mapX(pm.x);
            const py = mapY(pm.y);
            return (
              <g key={`pm-${pm.x}-${pm.label}`}>
                <circle cx={px} cy={py} r={4} fill={pm.color} />
                <text
                  x={px + 7}
                  y={py + 4}
                  fontSize={10.5}
                  fontWeight={590}
                  fill={pm.color}
                >
                  {pm.label}
                </text>
              </g>
            );
          })}

          {/* Axis labels */}
          <text
            x={padL + plotW / 2}
            y={height - 6}
            textAnchor="middle"
            fontSize={11}
            fill={theme.text.secondary}
          >
            {xLabel}
          </text>
          <text
            x={15}
            y={padT + plotH / 2}
            textAnchor="middle"
            fontSize={11}
            fill={theme.text.secondary}
            transform={`rotate(-90 15 ${padT + plotH / 2})`}
          >
            {yLabel}
          </text>
        </svg>
      </div>

      <Text size="small" tone="tertiary">
        {caption}
      </Text>
    </Stack>
  );
}

interface StemPoint {
  readonly x: number;
  readonly y: number;
  readonly label?: string;
}

interface StemPlotProps {
  readonly title: string;
  readonly xLabel: string;
  readonly yLabel: string;
  readonly caption: string;
  readonly xDomain: readonly [number, number];
  readonly yDomain: readonly [number, number];
  readonly xTicks: readonly number[];
  readonly yTicks: readonly { readonly value: number; readonly label?: string }[];
  readonly stems: readonly StemPoint[];
  readonly color: string;
  readonly height?: number;
}

function StemSvgPlot({
  title,
  xLabel,
  yLabel,
  caption,
  xDomain,
  yDomain,
  xTicks,
  yTicks,
  stems,
  color,
  height = 220,
}: StemPlotProps) {
  const theme = useHostTheme();
  const width = 540;
  const padL = 56;
  const padR = 20;
  const padT = 22;
  const padB = 42;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const mapX = (x: number) =>
    padL + ((x - xDomain[0]) / (xDomain[1] - xDomain[0])) * plotW;
  const mapY = (y: number) =>
    padT + (1 - (y - yDomain[0]) / (yDomain[1] - yDomain[0])) * plotH;

  const yZero = mapY(Math.max(yDomain[0], Math.min(yDomain[1], 0)));

  return (
    <Stack gap={6}>
      <Text weight="semibold">{title}</Text>
      <div
        style={{
          border: `1px solid ${theme.stroke.tertiary}`,
          borderRadius: theme.radius.md,
          background: theme.bg.editor,
          padding: "8px 10px 6px 6px",
        }}
      >
        <svg
          viewBox={`0 0 ${width} ${height}`}
          style={{ width: "100%", height: "auto", display: "block" }}
          role="img"
          aria-label={title}
        >
          {yTicks.map((yt) => {
            const py = mapY(yt.value);
            return (
              <g key={`syt-${yt.value}`}>
                <line
                  x1={padL}
                  y1={py}
                  x2={width - padR}
                  y2={py}
                  stroke={theme.stroke.tertiary}
                  strokeWidth={1}
                />
                <text
                  x={padL - 8}
                  y={py + 3.5}
                  textAnchor="end"
                  fontSize={10.5}
                  fill={theme.text.tertiary}
                >
                  {yt.label ?? String(yt.value)}
                </text>
              </g>
            );
          })}

          {xTicks.map((xt) => {
            const px = mapX(xt);
            return (
              <g key={`sxt-${xt}`}>
                <line
                  x1={px}
                  y1={padT}
                  x2={px}
                  y2={padT + plotH}
                  stroke={theme.stroke.tertiary}
                  strokeWidth={1}
                />
                <text
                  x={px}
                  y={padT + plotH + 15}
                  textAnchor="middle"
                  fontSize={10.5}
                  fill={theme.text.tertiary}
                >
                  {xt}
                </text>
              </g>
            );
          })}

          {/* Baseline at y = 0 */}
          <line
            x1={padL}
            y1={yZero}
            x2={width - padR}
            y2={yZero}
            stroke={theme.stroke.primary}
            strokeWidth={1.2}
          />

          <rect
            x={padL}
            y={padT}
            width={plotW}
            height={plotH}
            fill="none"
            stroke={theme.stroke.secondary}
            strokeWidth={1}
          />

          {/* Stems */}
          {stems.map((st, idx) => {
            const px = mapX(st.x);
            const py = mapY(st.y);
            const labelY = st.y >= 0 ? py - 8 : py + 15;
            return (
              <g key={`stem-${idx}-${st.x}`}>
                <line
                  x1={px}
                  y1={yZero}
                  x2={px}
                  y2={py}
                  stroke={color}
                  strokeWidth={2.2}
                />
                <circle cx={px} cy={py} r={4.2} fill={color} />
                {st.label && (
                  <text
                    x={px}
                    y={labelY}
                    textAnchor="middle"
                    fontSize={10.5}
                    fontWeight={590}
                    fill={theme.text.primary}
                  >
                    {st.label}
                  </text>
                )}
              </g>
            );
          })}

          <text
            x={padL + plotW / 2}
            y={height - 6}
            textAnchor="middle"
            fontSize={11}
            fill={theme.text.secondary}
          >
            {xLabel}
          </text>
          <text
            x={15}
            y={padT + plotH / 2}
            textAnchor="middle"
            fontSize={11}
            fill={theme.text.secondary}
            transform={`rotate(-90 15 ${padT + plotH / 2})`}
          >
            {yLabel}
          </text>
        </svg>
      </div>
      <Text size="small" tone="tertiary">
        {caption}
      </Text>
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 1: Sinusoid Fourier Transforms (01a, 01b, 01c)                         */
/* -------------------------------------------------------------------------- */

interface SinusoidTerm {
  readonly kind: "cos" | "sin";
  readonly amp: number;
  readonly omega: number;
}

interface SinusoidExercise {
  readonly id: string;
  readonly code: string;
  readonly formula: string;
  readonly defaultTMax: number;
  readonly yLimit: number;
  readonly terms: readonly [SinusoidTerm, SinusoidTerm];
  readonly eulerSteps: readonly string[];
  readonly figureFile: string;
}

const SINUSOID_EXERCISES: readonly SinusoidExercise[] = [
  {
    id: "01a",
    code: "01a",
    formula: "x(t) = 12 cos(7t) + 8 sin(13t)",
    defaultTMax: Number((2 * PI).toFixed(2)),
    yLimit: 22,
    terms: [
      { kind: "cos", amp: 12, omega: 7 },
      { kind: "sin", amp: 8, omega: 13 },
    ],
    eulerSteps: [
      "12 cos(7t) = 6 e^{j7t} + 6 e^{−j7t}  ↔  12π δ(ω − 7) + 12π δ(ω + 7)",
      "8 sin(13t) = −j4 e^{j13t} + j4 e^{−j13t}  ↔  −j8π δ(ω − 13) + j8π δ(ω + 13)",
      "X(ω) = j8π δ(ω + 13) + 12π δ(ω + 7) + 12π δ(ω − 7) − j8π δ(ω − 13)",
    ],
    figureFile: "figures/01a_12cos7t_plus_8sin13t.png",
  },
  {
    id: "01b",
    code: "01b",
    formula: "x(t) = 5 sin(24t) + 15 cos(82t)",
    defaultTMax: 1.0,
    yLimit: 22,
    terms: [
      { kind: "sin", amp: 5, omega: 24 },
      { kind: "cos", amp: 15, omega: 82 },
    ],
    eulerSteps: [
      "5 sin(24t) = −j(5/2) e^{j24t} + j(5/2) e^{−j24t}  ↔  −j5π δ(ω − 24) + j5π δ(ω + 24)",
      "15 cos(82t) = (15/2) e^{j82t} + (15/2) e^{−j82t}  ↔  15π δ(ω − 82) + 15π δ(ω + 82)",
      "X(ω) = 15π δ(ω + 82) + j5π δ(ω + 24) − j5π δ(ω − 24) + 15π δ(ω − 82)",
    ],
    figureFile: "figures/01b_5sin24t_plus_15cos82t.png",
  },
  {
    id: "01c",
    code: "01c",
    formula: "x(t) = 4 sin(17t) + 3 sin(63t)",
    defaultTMax: 1.2,
    yLimit: 8,
    terms: [
      { kind: "sin", amp: 4, omega: 17 },
      { kind: "sin", amp: 3, omega: 63 },
    ],
    eulerSteps: [
      "4 sin(17t) = −j2 e^{j17t} + j2 e^{−j17t}  ↔  −j4π δ(ω − 17) + j4π δ(ω + 17)",
      "3 sin(63t) = −j(3/2) e^{j63t} + j(3/2) e^{−j63t}  ↔  −j3π δ(ω − 63) + j3π δ(ω + 63)",
      "X(ω) = j3π δ(ω + 63) + j4π δ(ω + 17) − j4π δ(ω − 17) − j3π δ(ω − 63)",
    ],
    figureFile: "figures/01c_4sin17t_plus_3sin63t.png",
  },
];

function SinusoidTab() {
  const theme = useHostTheme();
  const [selectedId, setSelectedId] = useCanvasState<string>("sin_id", "01a");
  const [showComponents, setShowComponents] = useCanvasState<boolean>(
    "sin_components",
    false,
  );
  const [zoomWindow, setZoomWindow] = useCanvasState<string>("sin_zoom", "default");

  const ex =
    SINUSOID_EXERCISES.find((item) => item.id === selectedId) ??
    SINUSOID_EXERCISES[0];

  const tMax =
    zoomWindow === "0.5"
      ? 0.5
      : zoomWindow === "1.0"
        ? 1.0
        : zoomWindow === "2.0"
          ? 2.0
          : ex.defaultTMax;

  const computed = useMemo(() => {
    const nPts = 420;
    const sumPts: Array<[number, number]> = [];
    const c1Pts: Array<[number, number]> = [];
    const c2Pts: Array<[number, number]> = [];
    const [t1, t2] = ex.terms;

    for (let i = 0; i <= nPts; i++) {
      const t = (i / nPts) * tMax;
      const v1 =
        t1.kind === "cos"
          ? t1.amp * Math.cos(t1.omega * t)
          : t1.amp * Math.sin(t1.omega * t);
      const v2 =
        t2.kind === "cos"
          ? t2.amp * Math.cos(t2.omega * t)
          : t2.amp * Math.sin(t2.omega * t);
      c1Pts.push([t, v1]);
      c2Pts.push([t, v2]);
      sumPts.push([t, v1 + v2]);
    }

    interface ImpulseRow {
      omega: number;
      weightText: string;
      magPi: string;
      mag: number;
      phaseRad: number;
      phaseText: string;
    }

    const impulses: ImpulseRow[] = [];
    for (const term of ex.terms) {
      const mag = term.amp * PI;
      if (term.kind === "cos") {
        impulses.push({
          omega: -term.omega,
          weightText: `${term.amp}π`,
          magPi: `${term.amp}π`,
          mag,
          phaseRad: 0,
          phaseText: "0",
        });
        impulses.push({
          omega: term.omega,
          weightText: `${term.amp}π`,
          magPi: `${term.amp}π`,
          mag,
          phaseRad: 0,
          phaseText: "0",
        });
      } else {
        impulses.push({
          omega: -term.omega,
          weightText: `+j${term.amp}π`,
          magPi: `${term.amp}π`,
          mag,
          phaseRad: PI / 2,
          phaseText: "+π/2",
        });
        impulses.push({
          omega: term.omega,
          weightText: `−j${term.amp}π`,
          magPi: `${term.amp}π`,
          mag,
          phaseRad: -PI / 2,
          phaseText: "−π/2",
        });
      }
    }
    impulses.sort((a, b) => a.omega - b.omega);
    return { sumPts, c1Pts, c2Pts, impulses };
  }, [ex, tMax]);

  const maxOmega = Math.max(...computed.impulses.map((d) => Math.abs(d.omega)));
  const omegaPad = Math.ceil(maxOmega * 0.22);
  const maxMag = Math.max(...computed.impulses.map((d) => d.mag));
  const magTop = Math.ceil((maxMag * 1.24) / 10) * 10;

  const timeSeries: ContinuousSeries[] = [
    {
      name: ex.formula,
      color: theme.accent.primary,
      points: computed.sumPts,
    },
  ];
  if (showComponents) {
    const [t1, t2] = ex.terms;
    timeSeries.push(
      {
        name: `${t1.amp} ${t1.kind}(${t1.omega}t)`,
        color: theme.chart.palette.vibrantTeal,
        dashed: true,
        points: computed.c1Pts,
      },
      {
        name: `${t2.amp} ${t2.kind}(${t2.omega}t)`,
        color: theme.chart.palette.brightOrange,
        dashed: true,
        points: computed.c2Pts,
      },
    );
  }

  const avgPower =
    0.5 * ex.terms[0].amp * ex.terms[0].amp +
    0.5 * ex.terms[1].amp * ex.terms[1].amp;

  return (
    <Stack gap={20}>
      <Row align="center" justify="space-between" wrap gap={12}>
        <Row gap={8} wrap>
          {SINUSOID_EXERCISES.map((item) => (
            <Pill
              key={item.id}
              active={item.id === ex.id}
              onClick={() => setSelectedId(item.id)}
            >
              {`${item.code}: ${item.formula.replace("x(t) = ", "")}`}
            </Pill>
          ))}
        </Row>

        <Row gap={14} align="center" wrap>
          <Row gap={8} align="center">
            <Text size="small" tone="secondary" as="span">
              Overlay components
            </Text>
            <Toggle checked={showComponents} onChange={setShowComponents} />
          </Row>
          <Select
            value={zoomWindow}
            onChange={setZoomWindow}
            options={[
              {
                value: "default",
                label: `Course window (0 to ${ex.defaultTMax} s)`,
              },
              { value: "0.5", label: "Zoom: 0 to 0.5 s" },
              { value: "1.0", label: "Zoom: 0 to 1.0 s" },
              { value: "2.0", label: "Zoom: 0 to 2.0 s" },
            ]}
          />
        </Row>
      </Row>

      {/* Primary artifact: Continuous Time Waveform */}
      <Row gap={20} align="start" wrap>
        <div style={{ flex: "1 1 460px", minWidth: 0 }}>
          <ContinuousSvgPlot
            title={`Time-domain signal: ${ex.formula}`}
            xLabel="Time t (s)"
            yLabel="Amplitude x(t)"
            caption={`Source: Extra Fourier practice (${ex.figureFile}) · 420-point evaluation over [0, ${tMax} s]`}
            xDomain={[0, tMax]}
            yDomain={[-ex.yLimit, ex.yLimit]}
            xTicks={[
              0,
              Number((tMax * 0.25).toFixed(2)),
              Number((tMax * 0.5).toFixed(2)),
              Number((tMax * 0.75).toFixed(2)),
              Number(tMax.toFixed(2)),
            ]}
            yTicks={[
              { value: -ex.yLimit },
              { value: -ex.yLimit / 2 },
              { value: 0 },
              { value: ex.yLimit / 2 },
              { value: ex.yLimit },
            ]}
            series={timeSeries}
          />
        </div>

        <Stack gap={14} style={{ flex: "0 0 210px" }}>
          <Stat
            value={`${computed.impulses.length} δ-lines`}
            label={`±${ex.terms[0].omega} and ±${ex.terms[1].omega} rad/s`}
            tone="info"
          />
          <Stat
            value={`${maxMag.toFixed(2)}`}
            label={`Peak |weight| (${Math.round(maxMag / PI)}π)`}
          />
          <Stat
            value={`${avgPower.toFixed(1)}`}
            label="Mean power P_avg = Σ Aᵢ² / 2"
          />
        </Stack>
      </Row>

      {/* Impulse Magnitude & Phase Stems */}
      <Grid columns={2} gap={16}>
        <StemSvgPlot
          title="Magnitude of Dirac impulse weights |w(ω)|"
          xLabel="Angular frequency ω (rad/s)"
          yLabel="|weight of δ(ω)|"
          caption={`Source: Closed-form engineering CTFT (ω in rad/s) · Moduli of complex δ(ω − ω₀) weights`}
          xDomain={[-(maxOmega + omegaPad), maxOmega + omegaPad]}
          yDomain={[0, magTop]}
          xTicks={[
            -ex.terms[1].omega,
            -ex.terms[0].omega,
            0,
            ex.terms[0].omega,
            ex.terms[1].omega,
          ].sort((a, b) => a - b)}
          yTicks={[
            { value: 0 },
            { value: Math.round(magTop / 2) },
            { value: magTop },
          ]}
          stems={computed.impulses.map((imp) => ({
            x: imp.omega,
            y: imp.mag,
            label: imp.weightText,
          }))}
          color={theme.chart.palette.vibrantTeal}
        />

        <StemSvgPlot
          title="Phase of Dirac impulse weights ∠w(ω)"
          xLabel="Angular frequency ω (rad/s)"
          yLabel="arg(weight) (rad)"
          caption="Source: Euler identity · cos terms carry phase 0; +sin carries −π/2 at +ω₀ and +π/2 at −ω₀"
          xDomain={[-(maxOmega + omegaPad), maxOmega + omegaPad]}
          yDomain={[-PI, PI]}
          xTicks={[
            -ex.terms[1].omega,
            -ex.terms[0].omega,
            0,
            ex.terms[0].omega,
            ex.terms[1].omega,
          ].sort((a, b) => a - b)}
          yTicks={[
            { value: -PI / 2, label: "−π/2" },
            { value: 0, label: "0" },
            { value: PI / 2, label: "+π/2" },
          ]}
          stems={computed.impulses.map((imp) => ({
            x: imp.omega,
            y: imp.phaseRad,
            label: imp.phaseText,
          }))}
          color={theme.chart.palette.brightOrange}
        />
      </Grid>

      {/* Euler Step-by-Step Derivation Card + Impulse Table */}
      <Card>
        <CardHeader trailing={<Pill size="sm">Euler CTFT Derivation</Pill>}>
          {`Step-by-step closed-form transform for ${ex.formula}`}
        </CardHeader>
        <CardBody>
          <Stack gap={8}>
            <Text size="small" tone="secondary">
              Using engineering pairs <Code>{"cos(ω₀t) ↔ π[δ(ω−ω₀) + δ(ω+ω₀)]"}</Code>{" "}
              and <Code>{"sin(ω₀t) ↔ −jπ[δ(ω−ω₀) − δ(ω+ω₀)]"}</Code> from{" "}
              <Code>{"e^{jω₀t} ↔ 2π δ(ω − ω₀)"}</Code>:
            </Text>
            {ex.eulerSteps.map((line, i) => (
              <div
                key={line}
                style={{
                  padding: "8px 12px",
                  background:
                    i === ex.eulerSteps.length - 1
                      ? theme.fill.secondary
                      : theme.fill.quaternary,
                  borderRadius: theme.radius.sm,
                  fontFamily: "monospace",
                  fontSize: "12.5px",
                  color: theme.text.primary,
                }}
              >
                {line}
              </div>
            ))}
          </Stack>
        </CardBody>
      </Card>

      <Stack gap={8}>
        <H3>Impulse weight table across ω (rad/s)</H3>
        <Table
          headers={[
            "ω (rad/s)",
            "Complex weight w(ω)",
            "Exact |w|",
            "Numeric |w|",
            "Phase (rad)",
            "Numeric phase (rad)",
          ]}
          rows={computed.impulses.map((imp) => [
            imp.omega > 0 ? `+${imp.omega}` : `${imp.omega}`,
            <Code key={`w-${imp.omega}`}>{imp.weightText}</Code>,
            imp.magPi,
            imp.mag.toFixed(4),
            imp.phaseText,
            imp.phaseRad.toFixed(4),
          ])}
          columnAlign={["right", "left", "right", "right", "right", "right"]}
          striped
        />
      </Stack>
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 2: Rectangular Pulses & Parseval Energy (02 and 04)                    */
/* -------------------------------------------------------------------------- */

function PulsesTab() {
  const theme = useHostTheme();
  const [pulseMode, setPulseMode] = useCanvasState<string>("pulse_mode", "sym20");

  // Problem 02: A = 20 on [-4, 4] s -> X(w) = 40 sin(4w)/w, X(0) = 160
  const symData = useMemo(() => {
    const A = 20;
    const T = 4;
    const timePts: Array<[number, number]> = [
      [-8, 0],
      [-4.001, 0],
      [-4, A],
      [4, A],
      [4.001, 0],
      [8, 0],
    ];
    const magPts: Array<[number, number]> = [];
    const phasePts: Array<[number, number | null]> = [];
    const nW = 480;
    for (let i = 0; i <= nW; i++) {
      const w = -4 + (8 * i) / nW;
      const X = Math.abs(w) < 1e-7 ? 2 * A * T : (2 * A * Math.sin(w * T)) / w;
      const mag = Math.abs(X);
      magPts.push([w, mag]);
      if (mag < 0.8) {
        phasePts.push([w, null]);
      } else {
        phasePts.push([w, X >= 0 ? 0 : PI]);
      }
    }
    return { timePts, magPts, phasePts };
  }, []);

  // Problem 04: Causal pulse A = 3 on [0, 2) s, fs = 100 Hz, T_rec = 20 s -> X(0) = 6, E = 18
  const causalData = useMemo(() => {
    const A = 3;
    const width = 2;
    const magPts: Array<[number, number]> = [];
    const esdPts: Array<[number, number]> = [];
    const nF = 320;
    for (let i = 0; i <= nF; i++) {
      const f = (8 * i) / nF;
      // Continuous / high-fs limit of |X(f)| for rect of width 2, amp 3: |6 * sin(2*pi*f) / (2*pi*f)|
      const u = 2 * PI * f;
      const mag = f < 1e-7 ? A * width : Math.abs((A * width * Math.sin(u)) / u);
      magPts.push([f, mag]);
      esdPts.push([f, mag * mag]);
    }
    const timePts: Array<[number, number]> = [
      [0, A],
      [1.999, A],
      [2.0, 0],
      [20, 0],
    ];
    const powerPts: Array<[number, number]> = [
      [0, A * A],
      [1.999, A * A],
      [2.0, 0],
      [20, 0],
    ];
    return { magPts, esdPts, timePts, powerPts };
  }, []);

  return (
    <Stack gap={20}>
      <Row align="center" justify="space-between" wrap gap={10}>
        <Row gap={8} wrap>
          <Pill
            active={pulseMode === "sym20"}
            onClick={() => setPulseMode("sym20")}
          >
            02: Symmetric Pulse A = 20 on [−4, 4] s
          </Pill>
          <Pill
            active={pulseMode === "causal3"}
            onClick={() => setPulseMode("causal3")}
          >
            04: Causal Pulse A = 3 on [0, 2) s & Parseval Energy
          </Pill>
        </Row>
        <Text size="small" tone="tertiary">
          Sinc convention: sinc(u) = sin(πu)/(πu)
        </Text>
      </Row>

      {pulseMode === "sym20" ? (
        <Stack gap={18}>
          <Row gap={20} align="start" wrap>
            <div style={{ flex: "1 1 460px", minWidth: 0 }}>
              <ContinuousSvgPlot
                title="Symmetric rectangular pulse x(t) = 20 for |t| ≤ 4 s"
                xLabel="Time t (s)"
                yLabel="Amplitude x(t)"
                caption="Source: Problem 2 (figures/02_pulse_A20_from_-4_to_4.png) · Support [−4, +4] s (width 2T = 8 s)"
                xDomain={[-8, 8]}
                yDomain={[-2, 24]}
                xTicks={[-8, -4, 0, 4, 8]}
                yTicks={[{ value: 0 }, { value: 10 }, { value: 20 }]}
                series={[
                  {
                    name: "x(t)",
                    color: theme.accent.primary,
                    points: symData.timePts,
                  },
                ]}
                height={195}
              />
            </div>

            <Stack gap={14} style={{ flex: "0 0 210px" }}>
              <Stat value="160" label="DC peak X(0) = 2AT" tone="info" />
              <Stat value="nπ / 4" label="Spectral zeros (rad/s)" />
              <Stat value="3,200" label="Signal energy E = A²·(2T)" />
            </Stack>
          </Row>

          <Grid columns={2} gap={16}>
            <ContinuousSvgPlot
              title="Magnitude spectrum |X(ω)| = |40 sin(4ω)/ω| = 160 |sinc(4ω/π)|"
              xLabel="Angular frequency ω (rad/s)"
              yLabel="|X(ω)|"
              caption="Source: Analytical CTFT · Removable singularity at ω = 0 evaluates to X(0) = 160"
              xDomain={[-4, 4]}
              yDomain={[0, 180]}
              xTicks={[-4, -2, 0, 2, 4]}
              yTicks={[
                { value: 0 },
                { value: 80 },
                { value: 160 },
              ]}
              series={[
                {
                  name: "|X(ω)|",
                  color: theme.chart.palette.vibrantTeal,
                  points: symData.magPts,
                },
              ]}
              pointMarkers={[
                {
                  x: 0,
                  y: 160,
                  label: "X(0) = 160",
                  color: theme.chart.palette.brightOrange,
                },
              ]}
            />

            <ContinuousSvgPlot
              title="Phase spectrum arg X(ω) across main & negative sinc lobes"
              xLabel="Angular frequency ω (rad/s)"
              yLabel="arg X(ω) (rad)"
              caption="Source: Real-valued even pulse · Phase is 0 on positive lobes, π on negative lobes, undefined at zeros"
              xDomain={[-4, 4]}
              yDomain={[-0.4, 3.6]}
              xTicks={[-4, -2, 0, 2, 4]}
              yTicks={[
                { value: 0, label: "0" },
                { value: PI, label: "π" },
              ]}
              series={[
                {
                  name: "arg X(ω)",
                  color: theme.chart.palette.brightOrange,
                  points: symData.phasePts,
                },
              ]}
            />
          </Grid>

          <Card>
            <CardHeader trailing={<Pill size="sm">Closed-Form Integral</Pill>}>
              Derivation of X(ω) = 40 sin(4ω)/ω and zero crossings
            </CardHeader>
            <CardBody>
              <Stack gap={6}>
                <Text size="small">
                  1. Direct integral:{" "}
                  <Code>{"X(ω) = ∫_{-4}^{4} 20 e^{-jωt} dt = [20 / (-jω)] (e^{-j4ω} - e^{j4ω}) = 40 sin(4ω) / ω"}</Code>
                </Text>
                <Text size="small">
                  2. Removable singularity at DC via L&apos;Hospital / Taylor:{" "}
                  <Code>{"lim_{ω→0} 40 sin(4ω)/ω = 40 · 4 = 160 = Area"}</Code>
                </Text>
                <Text size="small">
                  3. Spectral nulls occur where <Code>{"4ω = nπ"}</Code> (
                  <Code>{"n = ±1, ±2, …"}</Code>), i.e.{" "}
                  <Code>{"ω = ±0.785, ±1.571, ±2.356, ±3.142 rad/s"}</Code>.
                </Text>
              </Stack>
            </CardBody>
          </Card>
        </Stack>
      ) : (
        <Stack gap={18}>
          <Row gap={20} align="start" wrap>
            <div style={{ flex: "1 1 460px", minWidth: 0 }}>
              <ContinuousSvgPlot
                title="Magnitude spectrum |X(f)| and energy density |X(f)|² (A = 3, 0 ≤ t < 2 s)"
                xLabel="Frequency f (Hz)"
                yLabel="Magnitude / Energy Density"
                caption="Source: pulse_of_fourier.m & fourier_of_a_pulse.mlx (fs = 100 Hz, N = 2000, T_rec = 20 s, Δf = 0.05 Hz)"
                xDomain={[0, 8]}
                yDomain={[0, 38]}
                xTicks={[0, 1, 2, 3, 4, 5, 6, 7, 8]}
                yTicks={[
                  { value: 0 },
                  { value: 6, label: "6" },
                  { value: 18, label: "18" },
                  { value: 36, label: "36" },
                ]}
                series={[
                  {
                    name: "|X(f)| (X(0) = 6)",
                    color: theme.chart.palette.vibrantTeal,
                    points: causalData.magPts,
                  },
                  {
                    name: "|X(f)|² (peak 36)",
                    color: theme.chart.palette.brightOrange,
                    points: causalData.esdPts,
                  },
                ]}
                pointMarkers={[
                  {
                    x: 0,
                    y: 6,
                    label: "X(0) = 6",
                    color: theme.chart.palette.vibrantTeal,
                  },
                  {
                    x: 0,
                    y: 36,
                    label: "|X(0)|² = 36",
                    color: theme.chart.palette.brightOrange,
                  },
                ]}
              />
            </div>

            <Stack gap={14} style={{ flex: "0 0 210px" }}>
              <Stat value="6.0000" label="DC value X(0) = A·τ" tone="info" />
              <Stat
                value="18.0000"
                label="Parseval energy E_time = E_freq"
                tone="success"
              />
              <Stat
                value="90.0000"
                label="Live-script typo Σ|x|²·df"
                tone="warning"
              />
            </Stack>
          </Row>

          <Grid columns={2} gap={16}>
            <ContinuousSvgPlot
              title="Time-domain pulse x(t) = 3 on [0, 2) s"
              xLabel="Time t (s)"
              yLabel="x(t)"
              caption="Source: pulse_of_fourier.m · Sampled at fs = 100 Hz over 20 s record"
              xDomain={[0, 20]}
              yDomain={[0, 3.6]}
              xTicks={[0, 2, 5, 10, 15, 20]}
              yTicks={[{ value: 0 }, { value: 3 }]}
              series={[
                {
                  name: "x(t)",
                  color: theme.accent.primary,
                  points: causalData.timePts,
                },
              ]}
              height={185}
            />

            <ContinuousSvgPlot
              title="Instantaneous power |x(t)|² = 9 on [0, 2) s (Area E = 18)"
              xLabel="Time t (s)"
              yLabel="|x(t)|²"
              caption="Source: Time-domain energy integral E_time = Δt · Σ|x[n]|² = 9 × 2 s = 18"
              xDomain={[0, 20]}
              yDomain={[0, 10.5]}
              xTicks={[0, 2, 5, 10, 15, 20]}
              yTicks={[{ value: 0 }, { value: 9 }]}
              series={[
                {
                  name: "|x(t)|²",
                  color: theme.chart.palette.purple,
                  points: causalData.powerPts,
                },
              ]}
              height={185}
            />
          </Grid>

          <Callout tone="warning" title="MATLAB script diagnostic: Parseval energy formula">
            In <Code>fourier_of_a_pulse.mlx</Code> and{" "}
            <Code>fourier_of_sinusoids_v2.mlx</Code>, the frequency-energy line
            computes <Code>sum(abs(x).^2) * df</Code> using time-domain{" "}
            <Code>x</Code> (<Code>1800 × 0.05 = 90</Code>) instead of scaled DFT{" "}
            <Code>X = fft(x)*dt</Code>. In <Code>pulse_of_fourier.m</Code>,{" "}
            <Code>sum(abs(X).^2) * df</Code> yields <Code>18.0000</Code>,
            matching <Code>E_time = 18.0000</Code> to machine precision.
          </Callout>
        </Stack>
      )}
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 3: Three-Tone FFT & Parseval Energy = 83 (03)                          */
/* -------------------------------------------------------------------------- */

function ThreeToneTab() {
  const theme = useHostTheme();
  const [toneFilter, setToneFilter] = useCanvasState<string>("tone_filter", "all");

  const waveform = useMemo(() => {
    const nPts = 420;
    const tEnd = 0.1;
    const sumPts: Array<[number, number]> = [];
    const t60: Array<[number, number]> = [];
    const t120: Array<[number, number]> = [];
    const t180: Array<[number, number]> = [];
    for (let i = 0; i <= nPts; i++) {
      const t = (i / nPts) * tEnd;
      const v60 = 3 * Math.cos(2 * PI * 60 * t);
      const v120 = 7 * Math.sin(2 * PI * 120 * t);
      const v180 = 5 * Math.cos(2 * PI * 180 * t);
      t60.push([t, v60]);
      t120.push([t, v120]);
      t180.push([t, v180]);
      sumPts.push([t, v60 + v120 + v180]);
    }
    return { sumPts, t60, t120, t180 };
  }, []);

  const activeSeries: ContinuousSeries[] =
    toneFilter === "60"
      ? [
          {
            name: "3 cos(2π·60t)",
            color: theme.chart.palette.vibrantTeal,
            points: waveform.t60,
          },
        ]
      : toneFilter === "120"
        ? [
            {
              name: "7 sin(2π·120t)",
              color: theme.chart.palette.brightOrange,
              points: waveform.t120,
            },
          ]
        : toneFilter === "180"
          ? [
              {
                name: "5 cos(2π·180t)",
                color: theme.chart.palette.purple,
                points: waveform.t180,
              },
            ]
          : [
              {
                name: "Composite x(t)",
                color: theme.accent.primary,
                points: waveform.sumPts,
              },
            ];

  return (
    <Stack gap={20}>
      <Row align="center" justify="space-between" wrap gap={10}>
        <Row gap={8} wrap>
          <Pill active={toneFilter === "all"} onClick={() => setToneFilter("all")}>
            Composite x(t)
          </Pill>
          <Pill active={toneFilter === "60"} onClick={() => setToneFilter("60")}>
            60 Hz Tone (A = 3)
          </Pill>
          <Pill active={toneFilter === "120"} onClick={() => setToneFilter("120")}>
            120 Hz Tone (A = 7)
          </Pill>
          <Pill active={toneFilter === "180"} onClick={() => setToneFilter("180")}>
            180 Hz Tone (A = 5)
          </Pill>
        </Row>
        <Text size="small" tone="tertiary">
          fs = 500 Hz · N = 1000 · T = 2.0 s · Δf = 0.5 Hz
        </Text>
      </Row>

      <Row gap={20} align="start" wrap>
        <div style={{ flex: "1 1 460px", minWidth: 0 }}>
          <ContinuousSvgPlot
            title="Three-tone composite waveform x(t) = 3cos(2π·60t) + 7sin(2π·120t) + 5cos(2π·180t)"
            xLabel="Time t (s)"
            yLabel="Amplitude x(t)"
            caption="Source: fourier_of_sinusoids_v3.mlx (figures/03_three_sinusoids_fft.png) · Zoomed 0.10 s window (6 fundamental cycles of 60 Hz)"
            xDomain={[0, 0.1]}
            yDomain={[-16, 16]}
            xTicks={[0, 0.025, 0.05, 0.075, 0.1]}
            yTicks={[
              { value: -15 },
              { value: -7.5 },
              { value: 0 },
              { value: 7.5 },
              { value: 15 },
            ]}
            series={activeSeries}
          />
        </div>

        <Stack gap={14} style={{ flex: "0 0 210px" }}>
          <Stat
            value="83.0000"
            label="Parseval energy E_time = E_freq"
            tone="success"
          />
          <Stat value="250 Hz" label="Nyquist limit (fs / 2)" tone="info" />
          <Stat value="Zero leakage" label="Integer cycles in T = 2.0 s" />
        </Stack>
      </Row>

      <Grid columns={2} gap={16}>
        <StemSvgPlot
          title="Scaled DFT magnitude |X(f)| where X = fft(x)·Δt (0 to 250 Hz)"
          xLabel="Frequency f (Hz)"
          yLabel="|X(f)| = |fft(x)·dt|"
          caption="Source: fourier_of_sinusoids_v3.mlx · Exact bin hits k = 120, 240, 360 give |X(f₀)| = (A/2)·T = A for T = 2 s"
          xDomain={[0, 250]}
          yDomain={[0, 8.8]}
          xTicks={[0, 60, 120, 180, 250]}
          yTicks={[{ value: 0 }, { value: 3 }, { value: 5 }, { value: 7 }]}
          stems={[
            { x: 60, y: 3.0, label: "60 Hz: 3.000" },
            { x: 120, y: 7.0, label: "120 Hz: 7.000" },
            { x: 180, y: 5.0, label: "180 Hz: 5.000" },
          ]}
          color={theme.chart.palette.vibrantTeal}
        />

        <Stack gap={12}>
          <Text weight="semibold">
            Parseval energy budget across tones (Total E = 83.000)
          </Text>
          <UsageBar
            total={83}
            topLeftLabel="E = T · Σ (Aᵢ² / 2) = 2.0 × (4.5 + 24.5 + 12.5)"
            topRightLabel="83.000 / 83.000"
            segments={[
              { id: "60hz", value: 9, color: "cyan" },
              { id: "120hz", value: 49, color: "orange" },
              { id: "180hz", value: 25, color: "purple" },
            ]}
          />
          <Table
            headers={[
              "Tone f₀ (Hz)",
              "DFT bin k",
              "|X(f₀)|",
              "Power A²/2",
              "2 s Energy",
              "Share",
            ]}
            rows={[
              [
                <Row key="s1" gap={6} align="center">
                  <Swatch color="cyan" style={{ width: 10, height: 10 }} />
                  <Text size="small" as="span">
                    60 Hz (cos)
                  </Text>
                </Row>,
                "120",
                "3.000",
                "4.5",
                "9.000",
                "10.8%",
              ],
              [
                <Row key="s2" gap={6} align="center">
                  <Swatch color="orange" style={{ width: 10, height: 10 }} />
                  <Text size="small" as="span">
                    120 Hz (sin)
                  </Text>
                </Row>,
                "240",
                "7.000",
                "24.5",
                "49.000",
                "59.0%",
              ],
              [
                <Row key="s3" gap={6} align="center">
                  <Swatch color="purple" style={{ width: 10, height: 10 }} />
                  <Text size="small" as="span">
                    180 Hz (cos)
                  </Text>
                </Row>,
                "360",
                "5.000",
                "12.5",
                "25.000",
                "30.1%",
              ],
            ]}
            columnAlign={["left", "right", "right", "right", "right", "right"]}
          />
          <Text size="small" tone="tertiary">
            Source: Two-sided Parseval check Σ|X[k]|²·Δf = 2×(3² + 7² + 5²)×0.5 = 83.0000.
          </Text>
        </Stack>
      </Grid>
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 4: Continuous & Discrete Convolution (05 and 06)                       */
/* -------------------------------------------------------------------------- */

function yClosedRampExp(t: number): number {
  if (t < 0) return 0;
  if (t <= 5) return 4 * (t - 1 + Math.exp(-t));
  if (t <= 10) return 20 - 4 * Math.exp(5 - t) + 4 * Math.exp(-t);
  return 20 * Math.exp(10 - t) - 4 * Math.exp(5 - t) + 4 * Math.exp(-t);
}

function ConvolutionTab() {
  const theme = useHostTheme();
  const [convProblem, setConvProblem] = useCanvasState<string>(
    "conv_prob",
    "ramp_exp",
  );
  const [cursorT, setCursorT] = useCanvasState<string>("conv_t0", "10.0");

  const t0 = Number(cursorT);

  const rampExpData = useMemo(() => {
    const nPts = 400;
    const xPts: Array<[number, number]> = [];
    const hPts: Array<[number, number]> = [];
    const yClosedPts: Array<[number, number]> = [];
    const yRiemannPts: Array<[number, number]> = [];

    // Also compute exact discrete Riemann sum with dt = 0.05 or 0.01 at sampled points
    // Note: in convolution_pulse.m, dt = 0.01 -> Riemann sum exceeds analytical by ~0.100 at peak
    const dt = 0.01;
    const N = 2000;
    const xArr = new Float64Array(N);
    const hArr = new Float64Array(N);
    for (let k = 0; k < N; k++) {
      const tk = k * dt;
      hArr[k] = Math.exp(-tk);
      xArr[k] = tk < 5 ? 4 * tk : tk < 10 ? 20 : 0;
    }

    for (let i = 0; i <= nPts; i++) {
      const t = (20 * i) / nPts;
      const xv = t < 5 ? 4 * t : t < 10 ? 20 : 0;
      const hv = Math.exp(-t);
      const yAnalytic = yClosedRampExp(t);
      xPts.push([t, xv]);
      hPts.push([t, hv]);
      yClosedPts.push([t, yAnalytic]);

      const k = Math.min(N - 1, Math.round(t / dt));
      let acc = 0;
      for (let ell = 0; ell <= k; ell++) {
        acc += xArr[ell] * hArr[k - ell] * dt;
      }
      yRiemannPts.push([t, acc]);
    }

    // Integrand x(tau) * h(t0 - tau) on tau in [0, 14]
    const overlapPts: Array<[number, number]> = [];
    for (let i = 0; i <= 280; i++) {
      const tau = (14 * i) / 280;
      const xTau = tau >= 0 && tau < 5 ? 4 * tau : tau >= 5 && tau < 10 ? 20 : 0;
      const hShift = t0 - tau >= 0 ? Math.exp(-(t0 - tau)) : 0;
      overlapPts.push([tau, xTau * hShift]);
    }

    return { xPts, hPts, yClosedPts, yRiemannPts, overlapPts };
  }, [t0]);

  const trapData = useMemo(() => {
    const xPts: Array<[number, number]> = [
      [-0.5, 0],
      [-0.001, 0],
      [0, 1],
      [1.999, 1],
      [2, 0],
      [4.5, 0],
    ];
    const hPts: Array<[number, number]> = [
      [-0.5, 0],
      [-0.001, 0],
      [0, 1],
      [0.999, 1],
      [1, 0],
      [4.5, 0],
    ];
    const yPts: Array<[number, number]> = [
      [-0.5, 0],
      [0, 0],
      [1, 1],
      [2, 1],
      [3, 0],
      [4.5, 0],
    ];
    return { xPts, hPts, yPts };
  }, []);

  const yAtCursor = yClosedRampExp(t0);

  return (
    <Stack gap={20}>
      <Row align="center" justify="space-between" wrap gap={10}>
        <Row gap={8} wrap>
          <Pill
            active={convProblem === "ramp_exp"}
            onClick={() => setConvProblem("ramp_exp")}
          >
            05: Ramp-Flat Pulse ∗ e^(−t) u(t)
          </Pill>
          <Pill
            active={convProblem === "trapezoid"}
            onClick={() => setConvProblem("trapezoid")}
          >
            06: Unequal Rectangular Pulses Trapezoid [0, 3]
          </Pill>
        </Row>

        {convProblem === "ramp_exp" && (
          <Row gap={8} align="center">
            <Text size="small" tone="secondary" as="span">
              Inspect shift t₀:
            </Text>
            <Select
              value={cursorT}
              onChange={setCursorT}
              options={[
                { value: "2.5", label: "t₀ = 2.5 s (Ramp overlap)" },
                { value: "5.0", label: "t₀ = 5.0 s (Ramp knee: 16.027)" },
                { value: "7.5", label: "t₀ = 7.5 s (Flat plateau rise)" },
                { value: "10.0", label: "t₀ = 10.0 s (Analytical peak: 19.973)" },
                { value: "12.5", label: "t₀ = 12.5 s (Exponential decay)" },
              ]}
            />
          </Row>
        )}
      </Row>

      {convProblem === "ramp_exp" ? (
        <Stack gap={18}>
          <Row gap={20} align="start" wrap>
            <div style={{ flex: "1 1 460px", minWidth: 0 }}>
              <ContinuousSvgPlot
                title="Convolution output y(t) = (x ∗ h)(t): Closed-form vs Discrete Riemann sum (Δt = 0.01 s)"
                xLabel="Time t (s)"
                yLabel="Output y(t)"
                caption="Source: convolution_pulse.m & convolution_pulse_loop.m (figures/05_convolution_ramp_pulse_exponential.png)"
                xDomain={[0, 20]}
                yDomain={[0, 22]}
                xTicks={[0, 5, 10, 15, 20]}
                yTicks={[{ value: 0 }, { value: 10 }, { value: 20 }]}
                series={[
                  {
                    name: "Analytical closed form",
                    color: theme.accent.primary,
                    points: rampExpData.yClosedPts,
                  },
                  {
                    name: "conv(x, h)·dt (Δt = 0.01 s)",
                    color: theme.chart.palette.brightOrange,
                    dashed: true,
                    points: rampExpData.yRiemannPts,
                  },
                ]}
                vMarkers={[
                  {
                    x: t0,
                    label: `t₀ = ${t0.toFixed(1)} s (y = ${yAtCursor.toFixed(3)})`,
                    color: theme.chart.palette.vibrantTeal,
                  },
                ]}
                pointMarkers={[
                  {
                    x: 10,
                    y: 19.9732,
                    label: "Peak 19.973 at t = 10 s",
                    color: theme.accent.primary,
                  },
                ]}
              />
            </div>

            <Stack gap={14} style={{ flex: "0 0 210px" }}>
              <Stat
                value="19.9732"
                label="Exact y(10) closed-form peak"
                tone="success"
              />
              <Stat
                value="20.073"
                label="Riemann peak at t = 9.99 s"
                tone="info"
              />
              <Stat
                value="1.0e−14"
                label="Loop vs conv() max diff"
              />
            </Stack>
          </Row>

          <Grid columns={2} gap={16}>
            <ContinuousSvgPlot
              title="Input x(t) (ramp 4t on [0,5), flat 20 on [5,10)) & scaled h(t) = 20·e^(−t)"
              xLabel="Time t (s)"
              yLabel="Amplitude"
              caption="Source: convolution_pulse.m · h(t) scaled ×20 here for visual comparison against x(t); true h(0) = 1.0"
              xDomain={[0, 15]}
              yDomain={[0, 22]}
              xTicks={[0, 5, 10, 15]}
              yTicks={[{ value: 0 }, { value: 10 }, { value: 20 }]}
              series={[
                {
                  name: "x(t)",
                  color: theme.accent.primary,
                  points: rampExpData.xPts.filter(([t]) => t <= 15),
                },
                {
                  name: "20 · h(t) = 20 e^(−t)",
                  color: theme.chart.palette.purple,
                  dashed: true,
                  points: rampExpData.hPts
                    .filter(([t]) => t <= 15)
                    .map(([t, v]) => [t, v !== null ? 20 * v : null]),
                },
              ]}
              height={200}
            />

            <ContinuousSvgPlot
              title={`Sliding integrand x(τ)·h(${t0.toFixed(1)} − τ) at shift t₀ = ${t0.toFixed(1)} s`}
              xLabel="Integration dummy variable τ (s)"
              yLabel="x(τ) · h(t₀ − τ)"
              caption={`Source: Area under integrand over τ ∈ [0, ${Math.min(10, t0).toFixed(1)}] s equals y(${t0.toFixed(1)}) = ${yAtCursor.toFixed(4)}`}
              xDomain={[0, 14]}
              yDomain={[0, 22]}
              xTicks={[0, 5, 10, 14]}
              yTicks={[{ value: 0 }, { value: 10 }, { value: 20 }]}
              series={[
                {
                  name: `x(τ)·e^(−(${t0.toFixed(1)}−τ))`,
                  color: theme.chart.palette.vibrantTeal,
                  points: rampExpData.overlapPts,
                },
              ]}
              height={200}
            />
          </Grid>

          <Card>
            <CardHeader trailing={<Pill size="sm">3 Piecewise Regimes</Pill>}>
              Analytical piecewise convolution y(t) = ∫ x(τ) e^(−(t−τ)) dτ
            </CardHeader>
            <CardBody>
              <Stack gap={6}>
                <Text size="small">
                  • <Text weight="semibold" as="span">0 ≤ t ≤ 5 s (Ramp entry):</Text>{" "}
                  <Code>{"y(t) = 4(t − 1 + e^{−t})"}</Code> →{" "}
                  <Code>{"y(5) = 16 + 4e^{−5} = 16.0270"}</Code>
                </Text>
                <Text size="small">
                  • <Text weight="semibold" as="span">5 &lt; t ≤ 10 s (Plateau saturation):</Text>{" "}
                  <Code>{"y(t) = 20 − 4e^{5−t} + 4e^{−t}"}</Code> →{" "}
                  <Code>{"y(10) = 20 − 4e^{−5} + 4e^{−10} = 19.9732"}</Code>
                </Text>
                <Text size="small">
                  • <Text weight="semibold" as="span">t &gt; 10 s (Exponential washout):</Text>{" "}
                  <Code>{"y(t) = (20e^{10} − 4e^{5} + 4) e^{−t}"}</Code>
                </Text>
                <Divider />
                <Text size="small" tone="secondary">
                  Script bug note: <Code>convlution_timeimpulse_ex.mlx</Code>{" "}
                  accumulates into uppercase <Code>S = s + …</Code> while reading
                  lowercase <Code>s = 0</Code>, leaving <Code>y(k) = 0</Code>;{" "}
                  <Code>convolution_pulse_loop.m</Code> fixes the case mismatch.
                </Text>
              </Stack>
            </CardBody>
          </Card>
        </Stack>
      ) : (
        <Stack gap={18}>
          <ContinuousSvgPlot
            title="Trapezoidal convolution y = x ∗ h of unequal unit pulses (widths 2 s and 1 s)"
            xLabel="Time t (s)"
            yLabel="Amplitude"
            caption="Source: convolution notes.docx (figures/06_convolution_notes_unequal_rects.png) · Support [0, 2+1] = [0, 3] s, plateau height min(2, 1) = 1.0"
            xDomain={[-0.5, 4.5]}
            yDomain={[-0.1, 1.35]}
            xTicks={[0, 1, 2, 3, 4]}
            yTicks={[{ value: 0 }, { value: 0.5 }, { value: 1.0 }]}
            series={[
              {
                name: "y(t) = (x ∗ h)(t) (trapezoid)",
                color: theme.accent.primary,
                points: trapData.yPts,
              },
              {
                name: "x(t) = 1 on [0, 2)",
                color: theme.chart.palette.vibrantTeal,
                dashed: true,
                points: trapData.xPts,
              },
              {
                name: "h(t) = 1 on [0, 1)",
                color: theme.chart.palette.brightOrange,
                dashed: true,
                points: trapData.hPts,
              },
            ]}
          />

          <Table
            headers={["Interval", "Overlap condition", "Closed-form y(t)", "Geometric behavior"]}
            rows={[
              ["t < 0", "No overlap", "0", "Disjoint before t = 0"],
              ["0 ≤ t < 1 s", "Partial entry [0, t]", "t", "Linearly rising ramp (slope +1)"],
              ["1 ≤ t < 2 s", "Full containment [t−1, t] ⊂ [0, 2]", "1", "Constant flat top (width 2 − 1 = 1 s)"],
              ["2 ≤ t < 3 s", "Partial exit [t−1, 2]", "3 − t", "Linearly falling ramp (slope −1)"],
              ["t ≥ 3 s", "Passed completely", "0", "Support ends at T₁ + T₂ = 3 s"],
            ]}
            columnAlign={["left", "left", "left", "left"]}
            striped
          />
        </Stack>
      )}
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 5: Signals Intro & MATLAB Quiz Matrices (07 and 08)                    */
/* -------------------------------------------------------------------------- */

const QUIZ_X = [8, 25, 60, 46, 6, 91, 18, 13, 89, 20, 72, 27, 84, 10, 59, 33, 2];

function QuizMatricesTab() {
  const theme = useHostTheme();
  const [sigKind, setSigKind] = useCanvasState<string>("intro_sig", "gated");

  const sigPlot = useMemo(() => {
    const nPts = 500;
    const mainPts: Array<[number, number]> = [];
    const envPos: Array<[number, number]> = [];
    const envNeg: Array<[number, number]> = [];

    for (let i = 0; i <= nPts; i++) {
      const t = i / nPts;
      const sine = 3 * Math.sin(2 * PI * 20 * t);
      const u1 = t >= 0.3 ? 1 : 0;
      const u2 = t >= 0.6 ? 1 : 0;
      const gate = u1 - u2;
      if (sigKind === "sine") {
        mainPts.push([t, sine]);
      } else if (sigKind === "pulse") {
        mainPts.push([t, gate]);
      } else if (sigKind === "damped") {
        const env = 3 * Math.exp(-5 * t);
        mainPts.push([t, sine * Math.exp(-5 * t)]);
        envPos.push([t, env]);
        envNeg.push([t, -env]);
      } else {
        mainPts.push([t, gate * sine]);
        envPos.push([t, gate * 3]);
      }
    }
    return { mainPts, envPos, envNeg };
  }, [sigKind]);

  // Quiz 2: 7x7 anti-diagonal of 7s, 3s elsewhere
  const antiMatrix = useMemo(() => {
    const n = 7;
    return Array.from({ length: n }, (_, r) =>
      Array.from({ length: n }, (__, c) => (c === n - 1 - r ? 7 : 3)),
    );
  }, []);

  // Quiz 3: 5x7 geometric column growth with cols 2 & 6 fixed
  const growMatrix = useMemo(() => {
    const rows = 5;
    const cols = 7;
    const m = Array.from({ length: rows }, () => Array<number>(cols).fill(0));
    for (let c = 0; c < cols; c++) m[0][c] = c + 1;
    for (let r = 1; r < rows; r++) {
      for (let c = 0; c < cols; c++) m[r][c] = 3 * m[r - 1][c];
    }
    for (let r = 0; r < rows; r++) {
      m[r][1] = 2;
      m[r][5] = 6;
    }
    return m;
  }, []);

  const quizY = QUIZ_X.filter((v) => v >= 14 && v <= 42);

  const cellBase: CSSProperties = {
    padding: "6px 8px",
    textAlign: "center",
    fontSize: "12px",
    fontFamily: "monospace",
    borderRadius: theme.radius.xs,
  };

  return (
    <Stack gap={22}>
      {/* Part A: Signals Intro */}
      <Stack gap={12}>
        <Row align="center" justify="space-between" wrap gap={8}>
          <H2>Signals Intro: Steps, Gating & Exponential Damping</H2>
          <Row gap={6} wrap>
            <Pill active={sigKind === "gated"} onClick={() => setSigKind("gated")}>
              Windowed 20 Hz Burst
            </Pill>
            <Pill active={sigKind === "damped"} onClick={() => setSigKind("damped")}>
              Damped 3sin(2π·20t)e^(−5t)
            </Pill>
            <Pill active={sigKind === "pulse"} onClick={() => setSigKind("pulse")}>
              two_step_unit(0.3, 0.6, 1)
            </Pill>
            <Pill active={sigKind === "sine"} onClick={() => setSigKind("sine")}>
              Continuous 20 Hz Sine
            </Pill>
          </Row>
        </Row>

        <ContinuousSvgPlot
          title={
            sigKind === "gated"
              ? "Pulse-gated sinusoid [u(t − 0.3) − u(t − 0.6)] · 3 sin(2π·20t)"
              : sigKind === "damped"
                ? "Exponentially damped sinusoid 3 sin(2π·20t) · e^(−5t)"
                : sigKind === "pulse"
                  ? "Rectangular gate u(t − 0.3) − u(t − 0.6) from two_step_unit_function.mlx"
                  : "Continuous 20 Hz sinusoid 3 sin(2π·20t)"
          }
          xLabel="Time t (s)"
          yLabel="Amplitude"
          caption="Source: signals_intro_v1*.mlx & two_step_unit_function.mlx (figures/07_signals_intro_steps_and_sine.png) · fs = 1000 Hz, N = 1000"
          xDomain={[0, 1.0]}
          yDomain={sigKind === "pulse" ? [-0.3, 1.3] : [-3.4, 3.4]}
          xTicks={[0, 0.2, 0.3, 0.5, 0.6, 0.8, 1.0]}
          yTicks={
            sigKind === "pulse"
              ? [{ value: 0 }, { value: 1 }]
              : [{ value: -3 }, { value: 0 }, { value: 3 }]
          }
          series={
            sigKind === "damped"
              ? [
                  {
                    name: "3 sin(2π·20t) e^(−5t)",
                    color: theme.accent.primary,
                    points: sigPlot.mainPts,
                  },
                  {
                    name: "±3 e^(−5t) envelope",
                    color: theme.chart.palette.brightOrange,
                    dashed: true,
                    points: sigPlot.envPos,
                  },
                ]
              : sigKind === "gated"
                ? [
                    {
                      name: "Windowed 20 Hz burst",
                      color: theme.accent.primary,
                      points: sigPlot.mainPts,
                    },
                    {
                      name: "Gate envelope (3·pulse)",
                      color: theme.chart.palette.vibrantTeal,
                      dashed: true,
                      points: sigPlot.envPos,
                    },
                  ]
                : [
                    {
                      name: sigKind === "pulse" ? "u(t−0.3)−u(t−0.6)" : "3 sin(2π·20t)",
                      color: theme.accent.primary,
                      points: sigPlot.mainPts,
                    },
                  ]
          }
          height={205}
        />
      </Stack>

      <Divider />

      {/* Part B: MATLAB Quiz Vector & Matrices */}
      <Stack gap={14}>
        <Row align="center" justify="space-between" wrap gap={12}>
          <H2>MATLAB Quiz Exercises 1–3 (Vector Filtering & Matrix Construction)</H2>
          <Text size="small" tone="secondary">
            Extracted <Code>{`count = ${quizY.length}`}</Code> ·{" "}
            <Code>{`y = [${quizY.join(", ")}]`}</Code>
          </Text>
        </Row>

        <Stack gap={6}>
          <Text weight="semibold">
            Quiz 1: Filter elements of x inside [14, 42] (17 input values, 5 retained)
          </Text>
          <BarChart
            categories={QUIZ_X.map((v, idx) => `x${idx + 1}=${v}`)}
            series={[
              {
                name: "Retained in y (14 ≤ x ≤ 42)",
                data: QUIZ_X.map((v) => (v >= 14 && v <= 42 ? v : 0)),
                tone: "success",
              },
              {
                name: "Excluded (<14 or >42)",
                data: QUIZ_X.map((v) => (v >= 14 && v <= 42 ? 0 : v)),
                tone: "neutral",
              },
            ]}
            stacked
            height={210}
            referenceLines={[
              { value: 14, label: "Min 14", tone: "info" },
              { value: 42, label: "Max 42", tone: "warning" },
            ]}
          />
          <Text size="small" tone="tertiary">
            Source: Matlab_exercises_BME3507C_Spring_26.pdf (figures/08_matlab_quiz_vector_and_matrices.png) · Logical indexing y = x(x &gt;= 14 &amp; x &lt;= 42)
          </Text>
        </Stack>

        <Grid columns={2} gap={16}>
          <Card>
            <CardHeader trailing={<Pill size="sm">7×7 Matrix</Pill>}>
              Quiz 2: 7s on anti-diagonal (c = 8 − r), 3s elsewhere
            </CardHeader>
            <CardBody>
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(7, minmax(0, 1fr))",
                  gap: 4,
                }}
              >
                {antiMatrix.flatMap((row, r) =>
                  row.map((val, c) => {
                    const isAnti = val === 7;
                    return (
                      <div
                        key={`anti-${r}-${c}`}
                        style={{
                          ...cellBase,
                          background: isAnti
                            ? theme.accent.control
                            : theme.fill.quaternary,
                          color: isAnti
                            ? theme.text.onAccent
                            : theme.text.secondary,
                          fontWeight: isAnti ? 590 : 400,
                        }}
                      >
                        {val}
                      </div>
                    );
                  }),
                )}
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardHeader trailing={<Pill size="sm">5×7 Matrix</Pill>}>
              Quiz 3: Row 1 = 1..7, ×3 down each row, cols 2 & 6 fixed
            </CardHeader>
            <CardBody>
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(7, minmax(0, 1fr))",
                  gap: 4,
                }}
              >
                {growMatrix.flatMap((row, r) =>
                  row.map((val, c) => {
                    const isFixedCol = c === 1 || c === 5;
                    return (
                      <div
                        key={`grow-${r}-${c}`}
                        style={{
                          ...cellBase,
                          background: isFixedCol
                            ? theme.fill.primary
                            : theme.fill.quaternary,
                          color: isFixedCol
                            ? theme.accent.primary
                            : theme.text.primary,
                          fontWeight: isFixedCol || r === 4 ? 590 : 400,
                        }}
                      >
                        {val}
                      </div>
                    );
                  }),
                )}
              </div>
            </CardBody>
          </Card>
        </Grid>
      </Stack>
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Tab 6: Biosignals (Sophia Alpha/Beta EEG) & Surface EMG Fatigue            */
/* -------------------------------------------------------------------------- */

const SOPHIA_FREQS = [
  "5.0", "5.6", "6.2", "6.8", "7.4", "8.0", "8.6", "9.2", "9.8", "10.4",
  "11.0", "11.6", "12.2", "12.8", "13.4", "14.0", "14.6", "15.2", "15.8",
  "16.4", "17.0", "17.6", "18.0", "18.8", "19.4", "20.0", "21.2", "22.4",
  "23.6", "24.8", "26.0",
];
const SOPHIA_ALPHA_E4 = [
  1.964, 2.019, 1.013, 0.806, 0.155, 1.133, 0.452, 1.931, 0.152, 2.573,
  0.969, 1.358, 1.336, 1.108, 1.089, 0.223, 0.097, 0.242, 0.237, 0.531,
  0.562, 0.592, 0.604, 0.569, 0.506, 0.419, 0.216, 0.141, 0.276, 0.372,
  0.382,
];
const SOPHIA_BETA_E4 = [
  1.049, 0.708, 0.432, 0.143, 0.111, 0.161, 0.484, 0.213, 1.075, 0.498,
  0.960, 0.542, 0.277, 1.310, 1.748, 0.977, 0.180, 0.802, 1.364, 0.698,
  0.197, 0.636, 1.643, 0.566, 0.946, 0.278, 0.116, 0.611, 0.382, 0.883,
  0.154,
];

const WELCH_HZ = [
  "68", "80", "92", "104", "116", "128", "140", "152", "164",
  "176", "188", "200", "212", "224", "236", "248", "260",
];
const WELCH_START_UV2 = [
  0.1, 6.1, 150.7, 807.1, 1389.2, 563.8, 1766.9, 1208.9, 533.3,
  658.2, 550.9, 375.8, 376.4, 424.3, 243.5, 260.1, 197.1,
];
const WELCH_END_UV2 = [
  0.1, 8.4, 39.9, 167.1, 96.0, 89.4, 227.9, 65.4, 134.4,
  29.4, 32.2, 28.4, 17.7, 9.6, 16.7, 9.2, 7.4,
];

const MUSCLE_TIME_S = [
  "0.0", "1.0", "2.0", "2.5", "3.5", "4.5", "5.5", "6.5", "7.5", "8.5",
  "9.0", "10.0", "11.0", "11.5", "12.5", "13.5", "14.0", "15.5", "16.5",
  "17.0", "18.0", "19.0", "19.5",
];
const MUSCLE_MEAS_LBS = [
  -0.07, -0.14, 2.19, 5.22, 4.80, 7.40, 0.41, 0.96, 1.23, 0.68,
  5.01, 7.93, 4.86, 4.48, 8.60, 4.60, 8.88, 3.85, 2.92,
  3.72, 3.95, 3.66, 3.29,
];
const MUSCLE_PRED_LBS = [
  0.38, 0.83, 2.66, 3.50, 3.59, 6.68, 1.54, 1.78, 1.77, 1.67,
  4.15, 5.98, 3.84, 3.64, 8.05, 5.32, 7.78, 5.45, 4.46,
  4.49, 5.57, 4.86, 4.27,
];

function BiosignalsTab() {
  const [eegTrimmed, setEegTrimmed] = useCanvasState<boolean>("eeg_trimmed", true);
  const [emgView, setEmgView] = useCanvasState<string>("emg_view", "psd");

  return (
    <Stack gap={22}>
      {/* Part A: Sophia EEG Alpha & Beta */}
      <Stack gap={14}>
        <Row align="center" justify="space-between" wrap gap={10}>
          <H2>Sophia Eyes-Closed EEG: Alpha (8–12 Hz) vs Beta (13–30 Hz)</H2>
          <Row gap={8} align="center">
            <Text size="small" tone="secondary" as="span">
              Band energy mode: {eegTrimmed ? "Transient-trimmed (t ≥ 0.175 s)" : "Raw export (N = 1000)"}
            </Text>
            <Toggle checked={eegTrimmed} onChange={setEegTrimmed} />
          </Row>
        </Row>

        <Row gap={20} align="start" wrap>
          <div style={{ flex: "1 1 460px", minWidth: 0 }}>
            <Stack gap={6}>
              <Text weight="semibold">
                Normalized EEG magnitude spectrum |FFT|/N (×10⁻⁴) across 5.0–26.0 Hz
              </Text>
              <LineChart
                categories={SOPHIA_FREQS.map((f) => `${f} Hz`)}
                series={[
                  {
                    name: "Alpha export (peak 2.573 at 10.4 Hz)",
                    data: SOPHIA_ALPHA_E4,
                    tone: "info",
                  },
                  {
                    name: "Beta export (peaks 1.748 at 13.4 Hz, 1.643 at 18.0 Hz)",
                    data: SOPHIA_BETA_E4,
                    tone: "warning",
                  },
                ]}
                height={235}
                valueSuffix=" ×10⁻⁴"
              />
              <Text size="small" tone="tertiary">
                Source: FT_Biosignals_1.mlx + sophia1eyesclosed_Export_alpha_beta.txt (fs = 200 Hz, N = 1000, Δf = 0.2 Hz)
              </Text>
            </Stack>
          </div>

          <Stack gap={14} style={{ flex: "0 0 215px" }}>
            <Stat
              value="10.4 Hz"
              label="Alpha band peak (2.57 × 10⁻⁴)"
              tone="info"
            />
            <Stat
              value="13.4 Hz"
              label="Beta band peak (1.75 × 10⁻⁴)"
              tone="warning"
            />
            <Stat
              value="5.51e−5"
              label="Alpha E_time = E_freq (V²·s)"
              tone="success"
            />
          </Stack>
        </Row>

        <Stack gap={6}>
          <Text weight="semibold">
            {eegTrimmed
              ? "Post-transient (t ≥ 0.175 s) EEG spectral band energy distribution (%)"
              : "Raw export (0–5.0 s, with 26-sample onset plateau) spectral band energy (%)"}
          </Text>
          <BarChart
            categories={[
              "<4 Hz (DC / Step)",
              "4–8 Hz (Theta)",
              "8–13 Hz (Alpha)",
              "13–30 Hz (Beta)",
              ">30 Hz (High-f)",
            ]}
            series={
              eegTrimmed
                ? [
                    {
                      name: "Alpha clean (t ≥ 0.175 s)",
                      data: [3.2, 24.5, 68.3, 4.0, 0.0],
                      tone: "info",
                    },
                    {
                      name: "Beta clean (t ≥ 0.175 s)",
                      data: [0.2, 0.1, 16.9, 77.9, 5.0],
                      tone: "warning",
                    },
                  ]
                : [
                    {
                      name: "Alpha raw (N = 1000)",
                      data: [77.5, 11.3, 7.6, 2.3, 1.3],
                      tone: "info",
                    },
                    {
                      name: "Beta raw (N = 1000)",
                      data: [59.5, 7.2, 8.1, 22.7, 2.6],
                      tone: "warning",
                    },
                  ]
            }
            valueSuffix="%"
            height={195}
          />
          <Text size="small" tone="tertiary">
            Source: figures/09b_ft_biosignals_band_analysis.png · Trimming the 0–0.175 s start-of-record clamped step shifts Alpha energy into 8–13 Hz (68.3%) and Beta energy into 13–30 Hz (77.9%).
          </Text>
        </Stack>
      </Stack>

      <Divider />

      {/* Part B: Surface EMG Fatigue & Grip Force Correlation */}
      <Stack gap={14}>
        <Row align="center" justify="space-between" wrap gap={10}>
          <H2>Surface EMG Grip Fatigue & Force Prediction (fs = 1000 Hz)</H2>
          <Row gap={8} wrap>
            <Pill active={emgView === "psd"} onClick={() => setEmgView("psd")}>
              Start vs End Squeeze PSD (data/*.csv)
            </Pill>
            <Pill active={emgView === "force"} onClick={() => setEmgView("force")}>
              20.3 s Force Correlation (muscle.mat)
            </Pill>
          </Row>
        </Row>

        <Table
          headers={[
            "Dataset / MATLAB Script",
            "Window (N, fs)",
            "E_time = E_freq",
            "RMS (mV)",
            "Mean Force",
            "Spectral / Fatigue Shift",
          ]}
          rows={[
            [
              "emg_squeeze_start.csv (statistical analysis.mlx)",
              "N = 2000 (2.0 s) / 3006 (3.0 s)",
              "0.2323 / 0.3272 mV²·s",
              "0.3408 / 0.3299",
              "33.80 / 33.02",
              "MNF = 165.5 Hz, MDF = 150.0 Hz (fresh motor unit firing)",
            ],
            [
              "emg_squeeze_end.csv (statistical analysis.mlx)",
              "N = 2000 (2.0 s) / 3006 (3.0 s)",
              "0.0223 / 0.0384 mV²·s",
              "0.1055 / 0.1131",
              "20.85 / 20.87",
              "MNF = 150.0 Hz (−9.4%), MDF = 139.4 Hz (−7.1%), force −38.3%",
            ],
            [
              "GripStrength.mlx — Saved Start Squeeze",
              "N = 2000, 1 kHz (2.0 s)",
              "0.20456 mV²·s",
              "0.3198",
              "Onset @ 0.6 s",
              "Broadband 20–130 Hz recruitment, FFT peak ~46 Hz (0.038 mV)",
            ],
            [
              "GripStrength.mlx — Saved End Squeeze",
              "N = 2000, 1 kHz (2.0 s)",
              "0.73919 mV²·s",
              "0.6079",
              "Sustained max",
              "+261.4% compensatory recruitment; synchronized 30–80 Hz (~45 Hz)",
            ],
          ]}
          columnAlign={["left", "left", "right", "right", "right", "left"]}
          rowTone={["info", "warning", "info", "success"]}
          striped
        />

        {emgView === "psd" ? (
          <Row gap={20} align="start" wrap>
            <div style={{ flex: "1 1 460px", minWidth: 0 }}>
              <Stack gap={6}>
                <Text weight="semibold">
                  Hann-windowed Welch Power Spectral Density (µV²/Hz): Start vs Fatigued End Squeeze
                </Text>
                <LineChart
                  categories={WELCH_HZ.map((f) => `${f} Hz`)}
                  series={[
                    {
                      name: "Start Squeeze (MNF 165.5 Hz, MDF 150.0 Hz, Force 33.0)",
                      data: WELCH_START_UV2,
                      tone: "info",
                    },
                    {
                      name: "End Squeeze (MNF 150.0 Hz, MDF 139.4 Hz, Force 20.9)",
                      data: WELCH_END_UV2,
                      tone: "danger",
                    },
                  ]}
                  height={225}
                  valueSuffix=" µV²/Hz"
                />
                <Text size="small" tone="tertiary">
                  Source: data/emg_squeeze_start.csv & data/emg_squeeze_end.csv (figures/10_grip_strength_emg_fatigue.png & 11_emg_statistical_analysis.png · fs = 1000 Hz, 500-pt Hann Welch)
                </Text>
              </Stack>
            </div>

            <Stack gap={14} style={{ flex: "0 0 215px" }}>
              <Stat
                value="−15.5 Hz"
                label="Mean freq shift (165.5 → 150.0 Hz)"
                tone="warning"
              />
              <Stat
                value="−88.2%"
                label="3 s EMG energy drop (0.327 → 0.038)"
                tone="danger"
              />
              <Stat
                value="−38.3%"
                label="Grip force drop (33.8 → 20.9)"
                tone="info"
              />
            </Stack>
          </Row>
        ) : (
          <Row gap={20} align="start" wrap>
            <div style={{ flex: "1 1 460px", minWidth: 0 }}>
              <Stack gap={6}>
                <Text weight="semibold">
                  LabScribe muscle.mat: Measured Grip Force vs Rectified-EMG Convolution Envelope (lbs)
                </Text>
                <LineChart
                  categories={MUSCLE_TIME_S.map((s) => `${s}s`)}
                  series={[
                    {
                      name: "Measured dynamometer force (lbs)",
                      data: MUSCLE_MEAS_LBS,
                      tone: "info",
                    },
                    {
                      name: "Conv(|EMG|, 200 ms boxcar) predicted force (lbs)",
                      data: MUSCLE_PRED_LBS,
                      tone: "success",
                    },
                  ]}
                  height={225}
                  beginAtZero={false}
                  valueSuffix=" lbs"
                />
                <Text size="small" tone="tertiary">
                  Source: EMGprocessing.m + muscle.mat (N = 20,269 samples, fs = 1000 Hz, 20.27 s; 0.5 s window means, least-squares scale 0.13 lbs/mV)
                </Text>
              </Stack>
            </div>

            <Stack gap={14} style={{ flex: "0 0 215px" }}>
              <Stat
                value="R = 0.9154"
                label="Force vs Conv(|EMG|) correlation"
                tone="success"
              />
              <Stat value="10.80 lbs" label="Peak measured grip force" tone="info" />
              <Stat value="200 ms" label="Causal moving-average kernel" />
            </Stack>
          </Row>
        )}
      </Stack>
    </Stack>
  );
}

/* -------------------------------------------------------------------------- */
/* Top-level BME 3507C Explorer Component                                     */
/* -------------------------------------------------------------------------- */

export default function Bme3507cVisualizationsExplorer() {
  const dispatch = useCanvasAction();
  const [activeTab, setActiveTab] = useCanvasState<TabId>("active_tab", "sinusoids");

  return (
    <Stack gap={20} style={{ padding: 20, maxWidth: 1120, margin: "0 auto" }}>
      {/* Page Header */}
      <Stack gap={8}>
        <Row align="center" justify="space-between" wrap gap={12}>
          <H1>BME 3507C Signals, Fourier & Biosignals Explorer</H1>
          <Row gap={8}>
            <Button
              variant="secondary"
              onClick={() =>
                dispatch({
                  type: "openFile",
                  path: "visualizations/bme3507c-fourier-convolution/generate_figures.py",
                })
              }
            >
              Open generate_figures.py
            </Button>
            <Button
              variant="ghost"
              onClick={() =>
                dispatch({
                  type: "openFile",
                  path: "visualizations/bme3507c-fourier-convolution/README.md",
                })
              }
            >
              Open README.md
            </Button>
          </Row>
        </Row>
        <Text tone="secondary">
          Interactive analytical & numerical companion for BME 3507C (Signals and
          Systems, Spring 2026): closed-form Dirac Fourier transforms, sinc
          spectra, Parseval energy checks, continuous/discrete convolution,
          MATLAB quiz matrices, Sophia Alpha/Beta EEG, and surface EMG fatigue.
        </Text>
      </Stack>

      {/* Module Navigation Bar */}
      <Row gap={8} wrap>
        {TABS.map((tab) => (
          <Pill
            key={tab.id}
            active={activeTab === tab.id}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </Pill>
        ))}
        <Spacer />
      </Row>

      <Divider />

      {/* Active Tab Content */}
      {activeTab === "sinusoids" && <SinusoidTab />}
      {activeTab === "pulses" && <PulsesTab />}
      {activeTab === "threetone" && <ThreeToneTab />}
      {activeTab === "convolution" && <ConvolutionTab />}
      {activeTab === "quiz" && <QuizMatricesTab />}
      {activeTab === "biosignals" && <BiosignalsTab />}

      <Divider />

      {/* Compact Collapsible Script Audit & Reference Index */}
      <CollapsibleSection
        title="Course MATLAB Script Audit & Figure Mapping (01a–11)"
        count={14}
        leading={<Swatch color="blue" />}
        trailing={<Text size="small" tone="tertiary">All Parseval & script typos verified</Text>}
      >
        <Stack gap={8} style={{ paddingTop: 8 }}>
          <Text size="small" tone="secondary">
            1. <Code>convlution_timeimpulse_ex.mlx</Code>: wrote{" "}
            <Code>S = s + …</Code> (case mismatch), fixed in{" "}
            <Code>convolution_pulse_loop.m</Code> (<Code>y(10) = 19.9732</Code>).
          </Text>
          <Text size="small" tone="secondary">
            2. <Code>fourier_of_a_pulse.mlx</Code>: summed{" "}
            <Code>|x|²·df = 90</Code> instead of <Code>|X|²·df = 18</Code>, fixed
            in <Code>pulse_of_fourier.m</Code>.
          </Text>
          <Text size="small" tone="secondary">
            3. <Code>FT_Biosignals_1.mlx</Code>: Alpha cell summed{" "}
            <Code>|x|²·df/fs² = 5.5145e−8</Code> (off by <Code>N = 1000</Code>);
            using <Code>X = fft(x)</Code> matches <Code>E_time = 5.5145e−5</Code>.
          </Text>
          <Text size="small" tone="secondary">
            4. <Code>statistical analysis.mlx</Code>: wrote <Code>fristemg</Code>{" "}
            and labeled the final <Code>Last EMG</Code> frequency energy line{" "}
            <Code>First EMG energy</Code> (<Code>0.022001 mV²·s</Code>).
          </Text>
        </Stack>
      </CollapsibleSection>
    </Stack>
  );
}
