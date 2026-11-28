import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Crisp, modern engineering stylesheet (180 DPI)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 1.1,
    "figure.facecolor": "#F8FAFC",
    "axes.facecolor": "#FFFFFF",
    "text.color": "#0F172A",
    "axes.labelcolor": "#1E293B",
    "xtick.color": "#334155",
    "ytick.color": "#334155",
})

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\architecture"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\architecture"

os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


def draw_box(ax, x, y, w, h, title, body_lines, header_bg="#1E293B", body_bg="#FFFFFF", border_col="#334155", title_fs=9.0, body_fs=7.6):
    """Helper to draw a clean header+body engineering card in axes coordinates."""
    hdr_h = min(h * 0.28, 0.065)
    body_h = h - hdr_h

    # Body rectangle
    body_rect = patches.FancyBboxPatch(
        (x, y), w, body_h,
        boxstyle="round,pad=0.004,rounding_size=0.012",
        facecolor=body_bg, edgecolor=border_col, lw=1.2, transform=ax.transAxes
    )
    ax.add_patch(body_rect)

    # Header rectangle
    hdr_rect = patches.FancyBboxPatch(
        (x, y + body_h - 0.005), w, hdr_h + 0.005,
        boxstyle="round,pad=0.004,rounding_size=0.012",
        facecolor=header_bg, edgecolor=border_col, lw=1.2, transform=ax.transAxes
    )
    ax.add_patch(hdr_rect)

    ax.text(
        x + w / 2.0, y + body_h + hdr_h / 2.0, title,
        ha="center", va="center", fontsize=title_fs, fontweight="bold", color="#FFFFFF", transform=ax.transAxes
    )

    if body_lines:
        n = len(body_lines)
        for i, line in enumerate(body_lines):
            ly = y + body_h - (i + 0.65) * (body_h / (n + 0.3))
            ax.text(
                x + 0.012, ly, line,
                ha="left", va="center", fontsize=body_fs, color="#0F172A", transform=ax.transAxes
            )


def generate_arm_handoff_fullstack_diagram():
    fig = plt.figure(figsize=(17.5, 12.5), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.12, 1.08], hspace=0.20, left=0.03, right=0.97, top=0.91, bottom=0.04)

    fig.suptitle(
        "Arm Handoff System — End-to-End Full-Stack Telemetry Architecture, Pin Map & 9-State Control FSM",
        fontsize=16, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Scope: 03_App-Development-Framework/final-projects/arm-handoff-system  |  Firmware: arm-handoff-controller.ino (8,820 B Flash / 27%, 911 B SRAM / 44%)",
        ha="center", va="center", fontsize=10.2, color="#475569", style="italic"
    )

    # =========================================================================
    # TOP ROW: Left = 5-Layer Full-Stack Architecture | Right = Pin & Pose Table
    # =========================================================================
    gs_top = gs[0].subgridspec(1, 2, width_ratios=[1.22, 1.0], wspace=0.10)
    ax_stack = fig.add_subplot(gs_top[0])
    ax_pins = fig.add_subplot(gs_top[1])

    ax_stack.axis("off")
    ax_stack.set_title(
        "A. 5-Layer Hardware-to-Web Telemetry Pipeline & API Contract",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    # Background container
    bg_stack = patches.FancyBboxPatch(
        (0.005, 0.01), 0.99, 0.97,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.2, transform=ax_stack.transAxes
    )
    ax_stack.add_patch(bg_stack)

    # 5 horizontal tier cards from top (Layer 1 Physical) to bottom (Layer 5 Web UI)
    layers = [
        (
            0.80, 0.165, "#1E3A8A", "#EFF6FF", "#3B82F6",
            "1. PHYSICAL PERIPHERAL LAYER (External 5V Servo Rail + Common GND)",
            [
                "• 4x Servos: Hand D4 (Open 170°/Close 115°), Wrist D7, Forearm D10, Elbow Base D12 (Scan 0°..135°)",
                "• HC-SR04 Ultrasonic: TRIG=D2, ECHO=D3 (Window: 3.0–14.1 cm, 2-sample spread <= 0.5 cm)",
                "• Optical RGB + 7-Seg: LEDs R=D5, G=D8, B=D6 + Photo A3 | 74HC595 DATA=D9, CLK=D11, LATCH=D13"
            ]
        ),
        (
            0.605, 0.165, "#065F46", "#ECFDF5", "#10B981",
            "2. ARDUINO UNO FIRMWARE (arm-handoff-controller.ino @ 16 MHz ATmega328P)",
            [
                "• Serial Engine (115200 baud, D0/D1 reserved): 't'/'T' -> 5-class RGB calibration saved[5][3]; 'p'/'P' -> dump",
                "• 3D Squared Euclidean Classifier: minimizes (G-g0)²+(R-r0)²+(B-b0)² across {Yellow, Green, Red, Blue, No Ball}",
                "• Emits structured UART lines after 3 consecutive matches: 'G=<g>, R=<r>, B=<b>' & 'classified=<token>'"
            ]
        ),
        (
            0.41, 0.165, "#92400E", "#FFFBEB", "#F59E0B",
            "3. EDGE TRANSPORT LAYER — Python Serial Bridge Service (COM3 @ 115200 8N1)",
            [
                "• PySerial non-blocking listener with port-contention guard (releases COM3 during avrdude STK500 flash)",
                "• Parses raw RGB tuple + classification token; computes nearest-neighbor confidence score [0.0..1.0]",
                "• Enriches payload with UTC ISO-8601 timestamp and device_id = 'arm-handoff-01'"
            ]
        ),
        (
            0.215, 0.165, "#5B21B6", "#F5F3FF", "#8B5CF6",
            "4. BACKEND API & PERSISTENCE — FastAPI Service + SQLite / PostgreSQL",
            [
                "• POST /api/v1/events  -> Validates schema, inserts event row, returns 200 OK {'ok': true, 'event_id': 'evt_123'}",
                "• GET  /api/v1/events/recent?limit=25  -> Streams latest N classification records for UI polling",
                "• GET  /api/v1/health  -> Bridge & database liveness check | Enforces <= 2.0 s end-to-end latency SLA"
            ]
        ),
        (
            0.02, 0.165, "#0F172A", "#F1F5F9", "#475569",
            "5. PRESENTATION LAYER — React / Next.js Real-Time Telemetry Dashboard",
            [
                "• Live Status Card: Current classified color (accessible text + icon badge) & last-seen timestamp",
                "• Event Stream Table & Class Frequency Chart: Real-time RGB(r,g,b) log + Y/G/R/B/No-Ball bar distribution",
                "• Latency & Reliability Panel: Sensor-to-UI moving average (<= 2.0s target) + offline 'No data' banner"
            ]
        ),
    ]

    for ly, lh, h_bg, b_bg, b_edge, l_title, l_lines in layers:
        draw_box(
            ax_stack, 0.025, ly, 0.72, lh, l_title, l_lines,
            header_bg=h_bg, body_bg=b_bg, border_col=b_edge, title_fs=8.3, body_fs=7.35
        )

    # Downward protocol arrows and side badges on the right 23% of ax_stack
    transitions = [
        (0.80, 0.77, "GPIO / ADC / PWM\npulseIn() & analogRead(A3)\nServo.write() @ 15ms/°", "#047857"),
        (0.605, 0.575, "USB CDC UART (COM3)\n115200 baud ASCII\nclassified=red", "#B45309"),
        (0.41, 0.38, "HTTP POST JSON\n/api/v1/events\n{r,g,b,class,conf}", "#6D28D9"),
        (0.215, 0.185, "1s REST Poll / WS\nGET /events/recent\nSLA <= 2.0 s", "#1E293B"),
    ]
    for y_top_arr, y_bot_arr, lbl_txt, col in transitions:
        ymid = (y_top_arr + y_bot_arr) / 2.0
        ax_stack.annotate(
            "", xy=(0.385, y_bot_arr - 0.002), xytext=(0.385, y_top_arr + 0.002),
            xycoords="axes fraction", textcoords="axes fraction",
            arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=13)
        )
        badge = patches.FancyBboxPatch(
            (0.765, ymid - 0.045), 0.215, 0.095,
            boxstyle="round,pad=0.005,rounding_size=0.015",
            facecolor="#FFFFFF", edgecolor=col, lw=1.3, transform=ax_stack.transAxes
        )
        ax_stack.add_patch(badge)
        ax_stack.text(
            0.872, ymid + 0.002, lbl_txt,
            ha="center", va="center", fontsize=7.2, fontweight="bold", color=col, transform=ax_stack.transAxes
        )
        ax_stack.annotate(
            "", xy=(0.762, ymid), xytext=(0.746, ymid),
            xycoords="axes fraction", textcoords="axes fraction",
            arrowprops=dict(arrowstyle="->", color=col, lw=1.2)
        )

    # Top Right: Hardware Pin Allocation & Pose Reference Table
    ax_pins.axis("off")
    ax_pins.set_title(
        "B. Verified Pin Map, Kinematic Poses & Upload Conflict Fixes",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    col_headers = ["Pin", "Constant", "Subsystem", "Verified Pose / Timing / De-Conflict Note"]
    col_widths = [0.11, 0.19, 0.20, 0.50]
    col_x = np.cumsum([0.0] + col_widths[:-1])

    pin_rows = [
        ("D0, D1", "UART RX/TX", "USB Serial", "115200 baud — Reserved (Fixed D1 HAND_PIN STK500 sync fault)", "#FEE2E2", "#991B1B"),
        ("D2, D3", "TRIG / ECHO", "HC-SR04 Sonar", "D2=OUT (10µs pulse), D3=IN (30ms timeout) | Gate: 3.0–14.1 cm", "#E0F2FE", "#075985"),
        ("D4", "HAND_PIN", "Gripper Servo", "Open = 170°, Closed = 115°, Hold = 300 ms, Drop = 500 ms", "#DCFCE7", "#166534"),
        ("D5, D6", "LED_R / LED_B", "RGB Strobe", "Red (D5) & Blue (D6): 300ms ON / 100ms OFF (Freed from servos)", "#FEF3C7", "#92400E"),
        ("D7", "WRIST_PIN", "Wrist Servo", "Scan: 55° -> Pickup: 98° -> Carry: 170° -> Drop: 170° (15ms/°)", "#DCFCE7", "#166534"),
        ("D8", "PIN_LED_G", "RGB Strobe", "Green (D8): 300ms ON / 100ms OFF | Channel 0 in reading[3]", "#FEF3C7", "#92400E"),
        ("D9,D11,D13", "DATA/CLK/LAT", "74HC595 7-Seg", "LSBFIRST glyphs: Y(0x76), G(0xBE), R(0x0A), B(0x3E), ?(0xCA)", "#F3E8FF", "#6B21A8"),
        ("D10", "FOREARM_PIN", "Forearm Servo", "Scan: 80° -> Pickup: 45° -> Carry: 170° -> Drop: 170° (15ms/°)", "#DCFCE7", "#166534"),
        ("D12", "ELBOW_PIN", "Base Yaw Servo", "Scan: 0°..135° (1°/10ms) | Drop: Y=180°, G=150°, R=120°, B=90°", "#DCFCE7", "#166534"),
        ("A3", "PIN_PHOTO", "Photoresistor", "10-bit ADC (0..1023): 10-sample avg (5ms step) per RGB channel", "#FCE7F3", "#9D174D"),
    ]

    y_hdr = 0.91
    h_hdr = 0.075
    for cx, cw, h_str in zip(col_x, col_widths, col_headers):
        r = patches.Rectangle((cx, y_hdr), cw, h_hdr, facecolor="#1E293B", edgecolor="#CBD5E1", lw=1.0, transform=ax_pins.transAxes)
        ax_pins.add_patch(r)
        ax_pins.text(cx + cw / 2.0, y_hdr + h_hdr / 2.0, h_str, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", transform=ax_pins.transAxes)

    row_h = 0.088
    for idx, (p_str, c_str, s_str, desc_str, bg_c, fg_c) in enumerate(pin_rows):
        yr = y_hdr - (idx + 1) * row_h
        row_vals = [p_str, c_str, s_str, desc_str]
        for ci, (cx, cw, val) in enumerate(zip(col_x, col_widths, row_vals)):
            cell_face = bg_c if ci in (0, 2) else "#FFFFFF"
            r = patches.Rectangle((cx, yr), cw, row_h, facecolor=cell_face, edgecolor="#CBD5E1", lw=0.9, transform=ax_pins.transAxes)
            ax_pins.add_patch(r)
            fw = "bold" if ci < 3 else "normal"
            col_t = fg_c if ci in (0, 2) else "#0F172A"
            ha_align = "center" if ci < 3 else "left"
            tx = cx + cw / 2.0 if ci < 3 else cx + 0.012
            ax_pins.text(tx, yr + row_h / 2.0, val, ha=ha_align, va="center", fontsize=7.45, fontweight=fw, color=col_t, transform=ax_pins.transAxes)

    # =========================================================================
    # BOTTOM ROW: 9-State Deterministic Control FSM Diagram
    # =========================================================================
    ax_fsm = fig.add_subplot(gs[1])
    ax_fsm.axis("off")
    ax_fsm.set_title(
        "C. Deterministic 9-State Firmware Finite State Machine (arm-handoff-controller.ino — Zero 'goto' Architecture)",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    fsm_bg = patches.FancyBboxPatch(
        (0.003, 0.01), 0.994, 0.96,
        boxstyle="round,pad=0.01,rounding_size=0.018",
        facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.2, transform=ax_fsm.transAxes
    )
    ax_fsm.add_patch(fsm_bg)

    # Top row of FSM (Left to Right: UNCALIBRATED -> STATE_SCAN -> STATE_DETECT -> STATE_PICKUP -> STATE_COLOR_SENSE)
    top_states = [
        (
            0.018, 0.54, 0.175, 0.36, "#334155", "#F1F5F9", "#64748B",
            "0. UNCALIBRATED GATE",
            [
                "• Init Pose: E=0°, F=80°,",
                "  W=55°, Hand=170° (Open)",
                "• Serial 't': Capture 5 RGB",
                "  classes -> saved[5][3]",
                "• Serial 'p': printColors()",
                "• Sets calibrated = true"
            ]
        ),
        (
            0.218, 0.54, 0.175, 0.36, "#1D4ED8", "#EFF6FF", "#3B82F6",
            "1. STATE_SCAN",
            [
                "• Sweep Elbow 0°..135°",
                "  (1° step, 10ms settle)",
                "• getStableDistance():",
                "  2 pings, spread <= 0.5cm",
                "• Gate: [3.0, 14.1] cm",
                "• Valid streak: 3..6 steps"
            ]
        ),
        (
            0.418, 0.54, 0.175, 0.36, "#0369A1", "#E0F2FE", "#0284C7",
            "2. STATE_DETECT",
            [
                "• Lock elbow at min-dist",
                "  angle (bestElbowAngle)",
                "• Verify gripper open:",
                "  moveServoSmooth(hand,170°)",
                "• Settle: POSE_SETTLE_MS",
                "  = 150 ms"
            ]
        ),
        (
            0.618, 0.54, 0.175, 0.36, "#047857", "#ECFDF5", "#10B981",
            "3. STATE_PICKUP",
            [
                "• Coordinated approach:",
                "  moveToPose(F=45°, W=98°)",
                "• Simultaneous 1° step",
                "  @ SERVO_SPEED = 15ms/°",
                "• Positions optical sensor",
                "  directly over target ball"
            ]
        ),
        (
            0.812, 0.54, 0.175, 0.36, "#B45309", "#FFFBEB", "#F59E0B",
            "4. STATE_COLOR_SENSE",
            [
                "• Up to 10 attempts (50ms)",
                "• Strobe G(D8), R(D5), B(D6)",
                "  + 10x ADC avg on A3",
                "• 3D Euclidean bestMatch()",
                "• Require 3 identical hits",
                "• 7-Seg + Serial 'classified='"
            ]
        ),
    ]

    # Bottom row of FSM (Right to Left: STATE_GRAB -> STATE_CARRY -> STATE_DELIVER -> STATE_DROP -> STATE_RESET)
    bot_states = [
        (
            0.812, 0.06, 0.175, 0.36, "#7C2D12", "#FFEDD5", "#EA580C",
            "5. STATE_GRAB",
            [
                "• Actuate gripper closed:",
                "  moveServoSmooth(hand,115°)",
                "• Hold torque for",
                "  GRIP_HOLD_MS = 300 ms",
                "• Secures classified ball",
                "  for vertical lift"
            ]
        ),
        (
            0.618, 0.06, 0.175, 0.36, "#6D28D9", "#F5F3FF", "#8B5CF6",
            "6. STATE_CARRY",
            [
                "• Lift to safe clearance:",
                "  moveToPose(F=170°, W=170°)",
                "• Prevents base collision",
                "  during yaw rotation",
                "• Settle: 150 ms"
            ]
        ),
        (
            0.418, 0.06, 0.175, 0.36, "#A21CAF", "#FDF4FF", "#D946EF",
            "7. STATE_DELIVER",
            [
                "• Rotate Elbow to color bin:",
                "  Yellow -> 180° | Green -> 150°",
                "  Red    -> 120° | Blue  -> 90°",
                "  NoBall -> 180°",
                "• Hold Pose(F=170°, W=170°)"
            ]
        ),
        (
            0.218, 0.06, 0.175, 0.36, "#BE123C", "#FFE4E6", "#F43F5E",
            "8. STATE_DROP",
            [
                "• Release ball into bin:",
                "  moveServoSmooth(hand,170°)",
                "• Dwell for release:",
                "  DROP_HOLD_MS = 500 ms",
                "• Transitions to home reset"
            ]
        ),
        (
            0.018, 0.06, 0.175, 0.36, "#0F172A", "#E2E8F0", "#475569",
            "9. STATE_RESET",
            [
                "• Lift F=170°, W=170°",
                "• Return Elbow -> 0°",
                "• Return Scan Pose:",
                "  Forearm=80°, Wrist=55°",
                "• Reset matchCount = 0,",
                "  detectedColor = -1"
            ]
        ),
    ]

    for sx, sy, sw, sh, h_bg, b_bg, b_edge, stitle, slines in top_states + bot_states:
        draw_box(ax_fsm, sx, sy, sw, sh, stitle, slines, header_bg=h_bg, body_bg=b_bg, border_col=b_edge, title_fs=8.2, body_fs=7.2)

    # Top-row horizontal forward arrows
    top_arrows = [
        (0.193, 0.218, 0.72, "Enter\n(cal=true)", "#334155"),
        (0.393, 0.418, 0.72, "Streak\n3..6 hits", "#1D4ED8"),
        (0.593, 0.618, 0.72, "Hand\n170°", "#0369A1"),
        (0.793, 0.812, 0.72, "At Ball\n(45°,98°)", "#047857"),
    ]
    for x0, x1, y_arr, lbl, col in top_arrows:
        ax_fsm.annotate(
            "", xy=(x1, y_arr), xytext=(x0, y_arr),
            xycoords="axes fraction", textcoords="axes fraction",
            arrowprops=dict(arrowstyle="-|>", color=col, lw=2.0, mutation_scale=12)
        )
        ax_fsm.text((x0 + x1) / 2.0, y_arr + 0.035, lbl, ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=col, transform=ax_fsm.transAxes)

    # Downward arrow from STATE_COLOR_SENSE (4) to STATE_GRAB (5)
    ax_fsm.annotate(
        "", xy=(0.90, 0.422), xytext=(0.90, 0.538),
        xycoords="axes fraction", textcoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color="#B45309", lw=2.2, mutation_scale=13)
    )
    ax_fsm.text(
        0.905, 0.48, "matchCount >= 3\n+ Emit Serial RGB",
        ha="left", va="center", fontsize=7.2, fontweight="bold", color="#B45309", transform=ax_fsm.transAxes
    )

    # Bottom-row horizontal leftward arrows (5 -> 6 -> 7 -> 8 -> 9)
    bot_arrows = [
        (0.812, 0.793, 0.24, "Gripped\n(115°)", "#7C2D12"),
        (0.618, 0.593, 0.24, "Lifted\n(170°)", "#6D28D9"),
        (0.418, 0.393, 0.24, "Aligned\nDrop°", "#A21CAF"),
        (0.218, 0.193, 0.24, "Opened\n(170°)", "#BE123C"),
    ]
    for x0, x1, y_arr, lbl, col in bot_arrows:
        ax_fsm.annotate(
            "", xy=(x1, y_arr), xytext=(x0, y_arr),
            xycoords="axes fraction", textcoords="axes fraction",
            arrowprops=dict(arrowstyle="-|>", color=col, lw=2.0, mutation_scale=12)
        )
        ax_fsm.text((x0 + x1) / 2.0, y_arr + 0.035, lbl, ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=col, transform=ax_fsm.transAxes)

    # Upward cycle loop arrow from STATE_RESET (9) back to STATE_SCAN (1)
    ax_fsm.annotate(
        "", xy=(0.25, 0.538), xytext=(0.12, 0.422),
        xycoords="axes fraction", textcoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color="#0F172A", lw=2.0, connectionstyle="arc3,rad=-0.15", mutation_scale=13)
    )
    ax_fsm.text(
        0.155, 0.485, "Next Scan Cycle (Elbow=0°)",
        ha="center", va="center", fontsize=7.3, fontweight="bold", color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#E2E8F0", edgecolor="#475569"),
        transform=ax_fsm.transAxes
    )

    # Fault/Timeout branch from STATE_COLOR_SENSE (4) -> STATE_RESET (9) along middle corridor
    ax_fsm.plot([0.83, 0.83, 0.17, 0.17], [0.54, 0.475, 0.475, 0.422], color="#DC2626", lw=1.6, linestyle="--", transform=ax_fsm.transAxes)
    ax_fsm.annotate(
        "", xy=(0.17, 0.422), xytext=(0.17, 0.45),
        xycoords="axes fraction", textcoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.8, mutation_scale=11)
    )
    ax_fsm.text(
        0.50, 0.478,
        "Abort / Fault Recovery Path: attempts == 10 (Unstable Optical Reading)  ->  clearDisplay() & Reset to Home Pose",
        ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#B91C1C",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="#FEF2F2", edgecolor="#EF4444"),
        transform=ax_fsm.transAxes
    )

    out_path_1 = os.path.join(OUT_DIR_1, "arm_handoff_fullstack_architecture.png")
    out_path_2 = os.path.join(OUT_DIR_2, "arm_handoff_fullstack_architecture.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


def generate_repo_master_architecture_diagram():
    fig = plt.figure(figsize=(18.0, 13.0), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.05, 1.15], hspace=0.22, left=0.03, right=0.97, top=0.91, bottom=0.04)

    fig.suptitle(
        "Intro-to-Mech-Design — Master Repository Architecture, Sketch Distribution & ATmega328P Pin Matrix",
        fontsize=16, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Comprehensive Map Across 4 Core Domains (85 Arduino Sketches, 13 Folder DIAGRAMS.md Specs & 14 High-Resolution Engineering Visuals)",
        ha="center", va="center", fontsize=10.2, color="#475569", style="italic"
    )

    # =========================================================================
    # TOP ROW: Left = 4 Core Domains Architecture | Right = Sketch Counts & MCU Ecosystem
    # =========================================================================
    gs_top = gs[0].subgridspec(1, 2, width_ratios=[1.28, 1.0], wspace=0.12)
    ax_dom = fig.add_subplot(gs_top[0])
    ax_chart = fig.add_subplot(gs_top[1])

    ax_dom.axis("off")
    ax_dom.set_title(
        "A. Repository Domain Taxonomy & Architectural Evolution (4 Core Engineering Pillars)",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    domain_cards = [
        (
            0.01, 0.51, 0.48, 0.46, "#1E3A8A", "#EFF6FF", "#3B82F6",
            "1. labs/ — Foundational Mechatronics Labs (38 Sketches)",
            [
                "• LED & Lab 1 (11 sketches): Digital button FSM (INPUT_PULLUP),",
                "  4V ADC comparator (819), triangle ramp & 250ms R/B strobe",
                "• 7-Seg & Optical Display (8 sketches): 74HC595 3-wire SIPO,",
                "  4-digit TDM (D5..D8), 3D RGB Euclidean k-NN classifier",
                "• Ultrasonic & Linear Display (9 sketches): HC-SR04 4-zone",
                "  servo/LED triggers + non-blocking 0..628mm stepper display",
                "• Stepper & KYLEauto (10 sketches): 8-phase half-step vs",
                "  4-phase wave drive (28BYJ-48) + 4-DOF ultrasonic grabber"
            ]
        ),
        (
            0.51, 0.51, 0.48, 0.46, "#065F46", "#ECFDF5", "#10B981",
            "2. robotic-arm/ — 4-DOF Manipulation & IK (37 Sketches + .h)",
            [
                "• Gen 1 (Open-Loop): Direct pot/joystick map() (A0..A5 -> Servos)",
                "• Gen 2 (Anti-Jitter): Dummy mux read (stableRead), EMA filter",
                "  (α=0.08..0.30), deadband [340..680], D9->D3 Timer1 conflict fix",
                "• Gen 3 (Autonomous FSM): 9-state non-blocking pick-and-place,",
                "  Median-of-3 + EWMA sonar, streak filter, auto-detach joints",
                "• Gen 4 (Analytical IK): arm_kinematics.h Law of Cosines",
                "  (L1=100mm, L2=80mm, z0=50mm) + FK plug-back (<2mm error)"
            ]
        ),
        (
            0.01, 0.01, 0.48, 0.46, "#7C2D12", "#FFF7ED", "#EA580C",
            "3. final-project/ — Autonomous Ball-Sort System (9+ Sketches)",
            [
                "• Evolution v1..v5: Strobe test -> Heuristic RGB -> 3D Euclidean",
                "  -> Ultrasonic + Color merge (v3) -> Fixed-station teach (v4/v5)",
                "• Copper Mesh & Analog Holder Sensors (A0, A1, A2, A4 > 500)",
                "• Culminating Engine (ball_sort_integrated / final_project_final_code):",
                "  - EEPROM v2 persistence (0xB011C0DE) for 7 poses + 5 RGB classes",
                "  - Arbitrary 4-ball target sequence ('s' -> e.g. BRYG)",
                "  - 3-Phase Audit -> Feasibility Check -> 4-Step In-Place Swap Dance"
            ]
        ),
        (
            0.51, 0.01, 0.48, 0.46, "#5B21B6", "#F5F3FF", "#8B5CF6",
            "4. 03_App-Development-Framework/ — Full-Stack Telemetry",
            [
                "• Firmware (arm-handoff-controller.ino): 9-state deterministic",
                "  switch(currentState) FSM, 115200 baud UART, zero pin conflicts",
                "• Edge Serial Bridge: Python COM3 listener, RGB & class parser,",
                "  nearest-neighbor confidence scoring, ISO-8601 UTC tagging",
                "• Backend API (FastAPI + SQLite/Postgres): POST /api/v1/events,",
                "  GET /api/v1/events/recent?limit=25, GET /api/v1/health",
                "• Web UI (React/Next.js): Live card, event table, class chart (<=2s SLA)"
            ]
        ),
    ]

    for dx, dy, dw, dh, h_bg, b_bg, b_edge, dtitle, dlines in domain_cards:
        draw_box(ax_dom, dx, dy, dw, dh, dtitle, dlines, header_bg=h_bg, body_bg=b_bg, border_col=b_edge, title_fs=8.4, body_fs=7.25)

    # Top Right: Horizontal Bar Chart of Sketch Counts + Hardware Ecosystem Summary
    ax_chart.set_title(
        "B. Sketch Inventory by Module & ATmega328P Peripheral Utilization",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    folders = [
        "03_App-Dev / arm-handoff-system",
        "final-project + final_code (root + v1..v5)",
        "labs / KYLEauto + KYLEauto_root",
        "labs / led_display + incomplete_turn",
        "labs / linear_distance_display",
        "labs / motor_bidirectional + Lab 3 + Lab 4",
        "labs / LED + mech_lab_final (Lab 1)",
        "labs / mech_design_lab_2_pt2_final",
        "labs / 4_digit_seven_segment_collection",
        "robotic-arm (Gen 1–4 + IK Collection)",
    ]
    counts = [1, 9, 2, 2, 3, 7, 11, 6, 6, 37]
    bar_colors = [
        "#8B5CF6", "#EA580C", "#0D9488", "#0284C7", "#2563EB",
        "#1D4ED8", "#3B82F6", "#60A5FA", "#38BDF8", "#10B981"
    ]

    y_pos = np.arange(len(folders))
    bars = ax_chart.barh(y_pos, counts, color=bar_colors, edgecolor="#1E293B", height=0.68, lw=0.9)

    for bar, cnt in zip(bars, counts):
        ax_chart.text(
            bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2.0,
            f"{cnt} sketch{'es' if cnt > 1 else ''}",
            va="center", ha="left", fontsize=8.0, fontweight="bold", color="#0F172A"
        )

    ax_chart.set_yticks(y_pos)
    ax_chart.set_yticklabels(folders, fontsize=8.0, fontweight="bold")
    ax_chart.set_xlim(0, 46)
    ax_chart.set_xlabel("Number of Arduino Sketches (.ino) in Module Scope", fontsize=9.0, fontweight="bold")
    ax_chart.grid(axis="x", linestyle=":", alpha=0.5)
    ax_chart.spines["top"].set_visible(False)
    ax_chart.spines["right"].set_visible(False)

    # Embedded ATmega328P Hardware Timer & Bus Callout Box inside ax_chart lower-right whitespace
    hw_box = patches.FancyBboxPatch(
        (0.42, 0.04), 0.56, 0.52,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor="#F8FAFC", edgecolor="#475569", lw=1.2, transform=ax_chart.transAxes
    )
    ax_chart.add_patch(hw_box)
    hw_lines = [
        ("ATmega328P Hardware Resource Map:", "#0F172A", "bold", 8.2, 0.50),
        ("• Timer0 (8-bit, D5/D6, 976 Hz): millis(), delay(), LED PWM", "#1E3A8A", "normal", 7.3, 0.41),
        ("• Timer1 (16-bit, D9/D10, 490 Hz): Servo.h hardware timer", "#065F46", "normal", 7.3, 0.33),
        ("  (Note: Servo.h disables analogWrite PWM on D9/D10!)", "#B91C1C", "bold", 7.1, 0.26),
        ("• Timer2 (8-bit, D3/D11, 490 Hz): Secondary PWM / Servo fix", "#7C2D12", "normal", 7.3, 0.19),
        ("• SAR ADC (10-bit, A0..A5): Pots, Photoresistor (A3), Mesh", "#5B21B6", "normal", 7.3, 0.12),
        ("• EEPROM (1 KB): 0xB011C0DE struct (7 poses + 5 RGB refs)", "#0F172A", "normal", 7.3, 0.06),
    ]
    for txt, col, fw, fs, yp in hw_lines:
        ax_chart.text(0.44, yp, txt, transform=ax_chart.transAxes, fontsize=fs, fontweight=fw, color=col, va="center")

    # =========================================================================
    # BOTTOM ROW: Master Cross-Project ATmega328P Pin Allocation Matrix
    # =========================================================================
    ax_mat = fig.add_subplot(gs[1])
    ax_mat.axis("off")
    ax_mat.set_title(
        "C. Master Cross-Project Arduino Uno (ATmega328P) Pin Allocation & Peripheral Matrix (D0–D13, A0–A5)",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    pins_cols = [
        "D0/D1", "D2", "D3", "D4", "D5", "D6", "D7",
        "D8", "D9", "D10", "D11", "D12", "D13",
        "A0", "A1", "A2", "A3", "A4/A5"
    ]

    systems_rows = [
        "1. labs/LED\n(PWM & Voltage Ctrl)",
        "2. labs/7-Seg + Linear\n(74HC595 + Stepper)",
        "3. labs/Ultrasonic\n(triggers & servo_led)",
        "4. labs/Stepper Motors\n(bidirectional / Lab 3 & 4)",
        "5. labs/KYLEauto_root\n(4-DOF Sonar Arm)",
        "6. robotic-arm/v4_ik\n(Analytical IK + Sonar)",
        "7. final-project/integrated\n(Audit + Swap-Repair)",
        "8. arm-handoff-system\n(Full-Stack Controller)",
    ]

    # Each cell: (text, category_key)
    # Categories:
    # 'UART': slate, 'SONAR': sky, 'SERVO': emerald, 'STEP': blue,
    # 'SR': purple, 'DIG': violet, 'LED': amber, 'ADC': rose, 'BTN': teal, 'FREE': white
    cat_styles = {
        "UART": ("#E2E8F0", "#1E293B"),
        "SONAR": ("#E0F2FE", "#0369A1"),
        "SERVO": ("#DCFCE7", "#15803D"),
        "STEP": ("#DBEAFE", "#1D4ED8"),
        "SR": ("#F3E8FF", "#6B21A8"),
        "DIG": ("#EDE9FE", "#5B21B6"),
        "LED": ("#FEF3C7", "#B45309"),
        "ADC": ("#FCE7F3", "#9D174D"),
        "BTN": ("#CCFBF1", "#0F766E"),
        "FREE": ("#FFFFFF", "#94A3B8"),
    }

    matrix_cells = [
        # Row 1: labs/LED
        [
            ("UART\n9600", "UART"), ("Btn 1\n(INPUT)", "BTN"), ("Red LED\n(PWM)", "LED"), ("—", "FREE"),
            ("Blue LED\n(PWM)", "LED"), ("Grn LED\n(PWM)", "LED"), ("Btn 2\n(Lab 1)", "BTN"),
            ("—", "FREE"), ("Yel LED\n(PWM)", "LED"), ("—", "FREE"), ("LED 3\n(B1&B2)", "LED"),
            ("LED 2\n(Btn 2)", "LED"), ("LED 1\n(Btn 1)", "LED"),
            ("Pot Wiper\n(0..1023)", "ADC"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE")
        ],
        # Row 2: labs/7-Seg + Linear Distance Display
        [
            ("UART\n9600", "UART"), ("74HC595\nLATCH", "SR"), ("74HC595\nDATA", "SR"), ("74HC595\nCLOCK", "SR"),
            ("Digit D4\nSelect", "DIG"), ("Digit D3\nSelect", "DIG"), ("Digit D2\nSelect", "DIG"),
            ("Digit D1\nSelect", "DIG"), ("Stepper\nIN1", "STEP"), ("Stepper\nIN2", "STEP"), ("Stepper\nIN3", "STEP"),
            ("Stepper\nIN4", "STEP"), ("Status\nLED", "LED"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE")
        ],
        # Row 3: labs/Ultrasonic (triggers & servo_led)
        [
            ("UART\n9600", "UART"), ("Red LED\n(<10cm)", "LED"), ("Yel LED\n(10-20cm)", "LED"), ("Grn LED\n(>=30cm)", "LED"),
            ("Zone 2\n(WIRING)", "LED"), ("Zone 3\n(WIRING)", "LED"), ("TRIG\n(WIRING)", "SONAR"),
            ("ECHO\n(WIRING)", "SONAR"), ("Servo\n(0..180°)", "SERVO"), ("—", "FREE"), ("—", "FREE"),
            ("HC-SR04\nTRIG", "SONAR"), ("HC-SR04\nECHO", "SONAR"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE")
        ],
        # Row 4: labs/Stepper Motors (motor_bidirectional, Lab 3, Lab 4)
        [
            ("UART\n9600", "UART"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"),
            ("—", "FREE"), ("ULN2003\nIN1 (Ph0)", "STEP"), ("ULN2003\nIN2 (Ph1)", "STEP"), ("ULN2003\nIN3 (Ph2)", "STEP"),
            ("ULN2003\nIN4 (Ph3)", "STEP"), ("—", "FREE"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE")
        ],
        # Row 5: labs/KYLEauto_root
        [
            ("UART\n9600", "UART"), ("TRIG\n(v1)", "SONAR"), ("Waist\nServo", "SERVO"), ("Wrist\n(v1)", "SERVO"),
            ("Shoulder\nServo", "SERVO"), ("Wrist\nServo", "SERVO"), ("Shoulder\n(v1)", "SERVO"),
            ("—", "FREE"), ("Claw\nServo", "SERVO"), ("HC-SR04\nTRIG", "SONAR"), ("HC-SR04\nECHO", "SONAR"),
            ("—", "FREE"), ("—", "FREE"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("—", "FREE")
        ],
        # Row 6: robotic-arm/v4_ik_pick_and_place (+ Gen 2 Pots/Joysticks)
        [
            ("UART\n115200", "UART"), ("HC-SR04\nTRIG", "SONAR"), ("HC-SR04\nECHO", "SONAR"), ("Gripper\nServo", "SERVO"),
            ("—", "FREE"), ("—", "FREE"), ("Wrist\nServo", "SERVO"),
            ("—", "FREE"), ("—", "FREE"), ("Forearm\nServo", "SERVO"), ("—", "FREE"),
            ("Base Yaw\nServo", "SERVO"), ("—", "FREE"),
            ("Joy/Pot\nCh 0", "ADC"), ("Joy/Pot\nCh 1", "ADC"), ("Joy/Pot\nCh 2", "ADC"), ("Joy/Pot\nCh 3", "ADC"), ("Joy Ch4/5\n(Gen 1/2)", "ADC")
        ],
        # Row 7: final-project/ball_sort_integrated & final_project_final_code
        [
            ("UART\n9600", "UART"), ("74HC595\nLATCH", "SR"), ("74HC595\nDATA", "SR"), ("74HC595\nCLOCK", "SR"),
            ("Elbow\nServo", "SERVO"), ("Forearm\nServo", "SERVO"), ("RGB LED\nRED", "LED"),
            ("RGB LED\nGREEN", "LED"), ("Wrist\nServo", "SERVO"), ("Hand\nServo", "SERVO"), ("Hand\n(test1)", "SERVO"),
            ("RGB LED\nBLUE", "LED"), ("—", "FREE"),
            ("Spot 1\n(>500)", "ADC"), ("Spot 2\n(>500)", "ADC"), ("Spot 3\n(>500)", "ADC"), ("Photo\nADC Ref", "ADC"), ("Spot 4\n(A4>500)", "ADC")
        ],
        # Row 8: 03_App-Development-Framework/arm-handoff-controller.ino
        [
            ("UART\n115200*", "UART"), ("HC-SR04\nTRIG", "SONAR"), ("HC-SR04\nECHO", "SONAR"), ("Hand\nServo", "SERVO"),
            ("RGB LED\nRED", "LED"), ("RGB LED\nBLUE", "LED"), ("Wrist\nServo", "SERVO"),
            ("RGB LED\nGREEN", "LED"), ("74HC595\nDATA", "SR"), ("Forearm\nServo", "SERVO"), ("74HC595\nCLOCK", "SR"),
            ("Elbow\nServo", "SERVO"), ("74HC595\nLATCH", "SR"),
            ("—", "FREE"), ("—", "FREE"), ("—", "FREE"), ("Photo\nADC Ref", "ADC"), ("—", "FREE")
        ],
    ]

    x_left_lbl = 0.005
    w_left_lbl = 0.135
    w_pin_col = (0.99 - x_left_lbl - w_left_lbl) / len(pins_cols)
    y_top_mat = 0.90
    h_hdr_mat = 0.075
    h_row_mat = 0.098

    # Top-left corner header
    tl_rect = patches.Rectangle((x_left_lbl, y_top_mat), w_left_lbl, h_hdr_mat, facecolor="#0F172A", edgecolor="#CBD5E1", lw=1.0, transform=ax_mat.transAxes)
    ax_mat.add_patch(tl_rect)
    ax_mat.text(x_left_lbl + w_left_lbl / 2.0, y_top_mat + h_hdr_mat / 2.0, "Subsystem / Sketch", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", transform=ax_mat.transAxes)

    # Pin column headers
    for ci, p_name in enumerate(pins_cols):
        cx = x_left_lbl + w_left_lbl + ci * w_pin_col
        is_analog = p_name.startswith("A")
        hdr_c = "#312E81" if is_analog else "#1E293B"
        r = patches.Rectangle((cx, y_top_mat), w_pin_col, h_hdr_mat, facecolor=hdr_c, edgecolor="#CBD5E1", lw=1.0, transform=ax_mat.transAxes)
        ax_mat.add_patch(r)
        ax_mat.text(cx + w_pin_col / 2.0, y_top_mat + h_hdr_mat / 2.0, p_name, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#FFFFFF", transform=ax_mat.transAxes)

    # Draw matrix rows
    for ri, sys_lbl in enumerate(systems_rows):
        yr = y_top_mat - (ri + 1) * h_row_mat
        # Row label
        rl_rect = patches.Rectangle((x_left_lbl, yr), w_left_lbl, h_row_mat, facecolor="#F1F5F9", edgecolor="#CBD5E1", lw=1.0, transform=ax_mat.transAxes)
        ax_mat.add_patch(rl_rect)
        ax_mat.text(x_left_lbl + 0.006, yr + h_row_mat / 2.0, sys_lbl, ha="left", va="center", fontsize=7.2, fontweight="bold", color="#0F172A", transform=ax_mat.transAxes)

        for ci, (cell_txt, cat_key) in enumerate(matrix_cells[ri]):
            cx = x_left_lbl + w_left_lbl + ci * w_pin_col
            bg_c, fg_c = cat_styles[cat_key]
            c_rect = patches.Rectangle((cx, yr), w_pin_col, h_row_mat, facecolor=bg_c, edgecolor="#CBD5E1", lw=0.85, transform=ax_mat.transAxes)
            ax_mat.add_patch(c_rect)
            fw = "bold" if cat_key != "FREE" else "normal"
            ax_mat.text(cx + w_pin_col / 2.0, yr + h_row_mat / 2.0, cell_txt, ha="center", va="center", fontsize=6.6, fontweight=fw, color=fg_c, transform=ax_mat.transAxes)

    # Bottom Legend Bar for Pin Categories
    legend_items = [
        ("SERVO: 4-DOF Servo PWM", "SERVO"),
        ("STEP: 28BYJ-48 / ULN2003", "STEP"),
        ("SONAR: HC-SR04 Trig/Echo", "SONAR"),
        ("SR: 74HC595 Shift Reg", "SR"),
        ("DIG: 4-Digit TDM Select", "DIG"),
        ("LED: RGB Strobe / Status LED", "LED"),
        ("ADC: Pot / Photo / Mesh", "ADC"),
        ("BTN: Digital Button Input", "BTN"),
        ("UART: USB Serial (D0/D1)", "UART"),
    ]
    w_leg = 0.985 / len(legend_items)
    for li, (l_txt, l_key) in enumerate(legend_items):
        lx = 0.005 + li * w_leg
        bg_c, fg_c = cat_styles[l_key]
        l_box = patches.FancyBboxPatch(
            (lx + 0.003, 0.02), w_leg - 0.006, 0.065,
            boxstyle="round,pad=0.003,rounding_size=0.01",
            facecolor=bg_c, edgecolor=fg_c, lw=1.1, transform=ax_mat.transAxes
        )
        ax_mat.add_patch(l_box)
        ax_mat.text(lx + w_leg / 2.0, 0.0525, l_txt, ha="center", va="center", fontsize=6.8, fontweight="bold", color=fg_c, transform=ax_mat.transAxes)

    out_path_1 = os.path.join(OUT_DIR_1, "repo_master_architecture_and_pin_matrix.png")
    out_path_2 = os.path.join(OUT_DIR_2, "repo_master_architecture_and_pin_matrix.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


if __name__ == "__main__":
    generate_arm_handoff_fullstack_diagram()
    generate_repo_master_architecture_diagram()
