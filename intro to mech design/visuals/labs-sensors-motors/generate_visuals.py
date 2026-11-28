import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Set global matplotlib styles for a crisp, modern engineering aesthetic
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

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\labs-sensors-motors"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\labs-sensors-motors"

os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


def generate_ultrasonic_diagram():
    fig = plt.figure(figsize=(16, 11.5), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.05, 1.35], hspace=0.28, left=0.05, right=0.96, top=0.91, bottom=0.05)

    # Overall Title Banner
    fig.suptitle(
        "HC-SR04 Ultrasonic Acoustic Time-of-Flight & Multi-Zone Actuation Architecture",
        fontsize=16, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Scope: ultrasonic_distance_triggers.ino  |  ultrasonic_distance_triggers/WIRING.md  |  ultrasonic_servo_led.ino  |  linear_distance_display.ino",
        ha="center", va="center", fontsize=10.5, color="#475569", style="italic"
    )

    # =========================================================================
    # TOP PANEL: HC-SR04 Trigger / Sonic Burst / Echo Timing & Physics Formula
    # =========================================================================
    gs_top = gs[0].subgridspec(1, 2, width_ratios=[1.65, 1.0], wspace=0.15)
    ax_wave = fig.add_subplot(gs_top[0])
    ax_math = fig.add_subplot(gs_top[1])

    ax_wave.set_title(
        "A1. HC-SR04 Acoustic Time-of-Flight Signal Timing Diagram (Single Measurement Cycle)",
        fontsize=12, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    # Time axis (normalized diagrammatic scale in microseconds: 0 to 1000 us)
    t = np.linspace(0, 1000, 4000)

    # 1. TRIG waveform (Pin D12 / Pin D7): LOW (0..40), HIGH (40..100 -> labeled 10 us), LOW
    trig = np.where((t >= 40) & (t <= 100), 1.0, 0.0)
    y_trig_offset = 4.2

    # 2. 40 kHz Ultrasonic Burst (8 cycles after TRIG falling edge: 110..270 -> labeled 8 cycles @ 40 kHz = 200 us)
    burst = np.zeros_like(t)
    mask_burst = (t >= 110) & (t <= 270)
    burst[mask_burst] = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 8 * (t[mask_burst] - 110) / 160.0))
    y_burst_offset = 2.2

    # 3. ECHO waveform (Pin D13 / Pin D8): HIGH from 270 to 858 (duration = t_us)
    echo = np.where((t >= 270) & (t <= 858), 1.0, 0.0)
    y_echo_offset = 0.2

    # Plot waveforms
    ax_wave.plot(t, trig * 1.2 + y_trig_offset, color="#2563EB", lw=2.4, label="TRIG (Pin D12 / D7)")
    ax_wave.fill_between(t, y_trig_offset, trig * 1.2 + y_trig_offset, color="#93C5FD", alpha=0.35)

    ax_wave.plot(t, burst * 1.2 + y_burst_offset, color="#D97706", lw=1.8, label="40 kHz Piezo TX Burst")
    ax_wave.fill_between(t, y_burst_offset, burst * 1.2 + y_burst_offset, color="#FDE68A", alpha=0.4)

    ax_wave.plot(t, echo * 1.2 + y_echo_offset, color="#059669", lw=2.4, label="ECHO (Pin D13 / D8)")
    ax_wave.fill_between(t, y_echo_offset, echo * 1.2 + y_echo_offset, color="#6EE7B7", alpha=0.35)

    # Guide dashed lines for timing edges
    for x_edge in [40, 100, 110, 270, 858]:
        ax_wave.axvline(x_edge, color="#94A3B8", linestyle="--", lw=0.9, zorder=1)

    # Annotations on waveforms
    ax_wave.annotate(
        "LOW (2 µs)", xy=(20, y_trig_offset + 0.15), xytext=(5, y_trig_offset + 0.65),
        fontsize=8.5, color="#1E40AF", fontweight="bold"
    )
    ax_wave.annotate(
        "HIGH = 10 µs Trigger\ndigitalWrite(trigPin, HIGH)",
        xy=(70, y_trig_offset + 1.2), xytext=(135, y_trig_offset + 0.85),
        fontsize=9, fontweight="bold", color="#1E40AF",
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#EFF6FF", edgecolor="#3B82F6", lw=1)
    )

    ax_wave.annotate(
        "8-Cycle Sonic Burst @ 40 kHz\n(Period = 25 µs, Burst = 200 µs)",
        xy=(190, y_burst_offset + 1.2), xytext=(310, y_burst_offset + 0.85),
        fontsize=9, fontweight="bold", color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFBEB", edgecolor="#F59E0B", lw=1)
    )

    # Double-headed arrow for ECHO pulse width
    ax_wave.annotate(
        "", xy=(270, y_echo_offset + 0.6), xytext=(858, y_echo_offset + 0.6),
        arrowprops=dict(arrowstyle="<->", color="#047857", lw=2.0)
    )
    ax_wave.text(
        564, y_echo_offset + 0.78,
        "duration = pulseIn(echoPin, HIGH)  [Round-Trip Time-of-Flight in µs]",
        ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#065F46",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ECFDF5", edgecolor="#10B981", lw=1)
    )

    ax_wave.text(
        925, y_echo_offset + 0.55,
        "Next Ping\nafter\ndelay(450 ms)",
        ha="center", va="center", fontsize=8.5, color="#475569",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F1F5F9", edgecolor="#94A3B8")
    )

    ax_wave.set_yticks([y_echo_offset + 0.6, y_burst_offset + 0.6, y_trig_offset + 0.6])
    ax_wave.set_yticklabels([
        "ECHO Pin\n(D13 / D8)",
        "40 kHz TX\nAcoustic Burst",
        "TRIG Pin\n(D12 / D7)"
    ], fontsize=9.5, fontweight="bold")
    ax_wave.set_xlim(0, 1000)
    ax_wave.set_ylim(-0.1, 6.0)
    ax_wave.set_xticks([40, 100, 270, 564, 858])
    ax_wave.set_xticklabels([
        "t = 0 µs\n(Trig Rise)",
        "t = 10 µs\n(Trig Fall)",
        "Echo Rise\n(Burst End)",
        "Acoustic Reflection\n(Target @ d cm)",
        "Echo Fall\n(duration µs)"
    ], fontsize=8.5)
    ax_wave.grid(axis="y", linestyle=":", alpha=0.4)
    ax_wave.spines["top"].set_visible(False)
    ax_wave.spines["right"].set_visible(False)

    # Right sub-panel: Physics & Conversion Reference Card
    ax_math.axis("off")
    ax_math.set_title(
        "A2. Acoustic Conversion Math & Timing Spec",
        fontsize=12, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    card = patches.FancyBboxPatch(
        (0.02, 0.02), 0.96, 0.94,
        boxstyle="round,pad=0.03,rounding_size=0.04",
        facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.5, transform=ax_math.transAxes
    )
    ax_math.add_patch(card)

    math_lines = [
        ("1. Speed of Sound Conversion:", "#0F172A", 10.0, "bold", 0.88),
        (r"$v_{\mathrm{sound}} \approx 340\ \mathrm{m/s} = 0.034\ \mathrm{cm/\mu s} = 0.34\ \mathrm{mm/\mu s}$", "#1E40AF", 10.5, "normal", 0.80),
        ("2. One-Way Distance Formula (Arduino Code):", "#0F172A", 10.0, "bold", 0.70),
        (r"$\mathrm{distance\ (cm)} = \frac{\mathrm{duration\ (\mu s)} \times 0.034}{2}$", "#047857", 12.0, "bold", 0.60),
        ("3. Threshold Echo Pulse Durations:", "#0F172A", 10.0, "bold", 0.48),
        ("• d = 10.0 cm (100 mm / 3.94 in)  →  duration = 588 µs", "#B91C1C", 9.2, "bold", 0.40),
        ("• d = 20.0 cm (200 mm / 7.87 in)  →  duration = 1176 µs", "#B45309", 9.2, "bold", 0.33),
        ("• d = 30.0 cm (300 mm / 11.81 in) →  duration = 1765 µs", "#047857", 9.2, "bold", 0.26),
        ("4. Loop & Non-Blocking Timers:", "#0F172A", 10.0, "bold", 0.16),
        ("• LED Blink: BLINK_INTERVAL_MS = 300 ms (millis() toggle)\n• Sample Delay: delay(450 ms) per ultrasonic ping", "#334155", 8.8, "normal", 0.07),
    ]
    for text_str, col, fsize, fweight, ypos in math_lines:
        ax_math.text(0.06, ypos, text_str, transform=ax_math.transAxes, fontsize=fsize, fontweight=fweight, color=col, va="center")

    # =========================================================================
    # BOTTOM PANEL: Spatial Distance Zones & Cross-Sketch Actuator Mapping
    # =========================================================================
    ax_zones = fig.add_subplot(gs[1])
    ax_zones.set_title(
        "B. Spatial Distance Threshold Zones (cm / mm / inches) Mapped to LED States, Servo Angles & 7-Segment Linear Display",
        fontsize=12, fontweight="bold", loc="left", pad=12, color="#0F172A"
    )

    ax_zones.set_xlim(-9.5, 45.0)
    ax_zones.set_ylim(0.0, 6.2)

    # Zone background vertical spans (0-10, 10-20, 20-30, 30-45 cm)
    zones_meta = [
        (0.0, 10.0, "#FEE2E2", "#EF4444", "ZONE 1: CRITICAL (< 10 cm)\n0–100 mm  |  0.00–3.94 in"),
        (10.0, 20.0, "#FEF3C7", "#F59E0B", "ZONE 2: WARNING (10–20 cm)\n100–200 mm  |  3.94–7.87 in"),
        (20.0, 30.0, "#F1F5F9", "#64748B", "ZONE 3: DEADBAND (20–30 cm)\n200–300 mm  |  7.87–11.81 in"),
        (30.0, 45.0, "#D1FAE5", "#10B981", "ZONE 4: SAFE / CLEAR (≥ 30 cm)\n≥ 300 mm  |  ≥ 11.81 in"),
    ]

    for x0, x1, bg_col, border_col, title_txt in zones_meta:
        rect = patches.Rectangle((x0, 1.15), x1 - x0, 4.95, facecolor=bg_col, edgecolor=border_col, lw=1.5, alpha=0.65)
        ax_zones.add_patch(rect)
        # Header banner for each zone
        hdr = patches.Rectangle((x0, 5.45), x1 - x0, 0.65, facecolor=border_col, edgecolor=border_col, lw=1.0, alpha=0.9)
        ax_zones.add_patch(hdr)
        ax_zones.text(
            (x0 + x1) / 2.0, 5.77, title_txt,
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#FFFFFF"
        )

    # Left column labels for the 4 ultrasonic rows + 1 bottom linear display bar
    row_headers = [
        (4.90, "LED Indicator State\n(triggers.ino & servo_led.ino)\nPins: Red D2, Yel D3, Grn D4"),
        (3.95, "Cumulative LED Bar\n(WIRING.md Spec)\nPins: D3, D5, D6 (Trig D7/Echo D8)"),
        (2.95, "Servo Angle Response\n(ultrasonic_distance_triggers.ino)\nServo Signal: Pin D9"),
        (1.85, "Full-Range Servo Response\n(ultrasonic_servo_led.ino)\nServo Signal: Pin D9 (0°–180°)"),
        (0.55, "Stepper + 4-Digit 7-Seg\n(linear_distance_display.ino)\n74HC595 D2-D4, Digits D5-D8"),
    ]

    for y_c, label_str in row_headers:
        lbl_box = patches.FancyBboxPatch(
            (-9.3, y_c - 0.42), 9.0, 0.84,
            boxstyle="round,pad=0.05,rounding_size=0.15",
            facecolor="#1E293B", edgecolor="#0F172A", lw=1.0
        )
        ax_zones.add_patch(lbl_box)
        ax_zones.text(-4.8, y_c, label_str, ha="center", va="center", fontsize=8.3, fontweight="bold", color="#F8FAFC")

    # Horizontal row dividers across 0..45 cm
    for y_div in [4.42, 3.45, 2.40, 1.15]:
        ax_zones.plot([0, 45], [y_div, y_div], color="#94A3B8", lw=1.0, linestyle="--")

    # Populate cells for each zone
    cell_data = [
        # Row 1: LED state (D2, D3, D4)
        (5.0, 4.90, "RED LED (Pin D2)\nBLINKS @ 300 ms\n(Yel D3=LOW, Grn D4=LOW)", "#991B1B", "#FFFFFF"),
        (15.0, 4.90, "YELLOW LED (Pin D3)\nBLINKS @ 300 ms\n(Red D2=LOW, Grn D4=LOW)", "#92400E", "#FFFFFF"),
        (25.0, 4.90, "ALL LEDs OFF\nD2=LOW, D3=LOW, D4=LOW\n(Transition Deadband)", "#334155", "#F8FAFC"),
        (37.5, 4.90, "GREEN LED (Pin D4)\nSTEADY HIGH (Always ON)\n(Red D2=LOW, Yel D3=LOW)", "#065F46", "#FFFFFF"),

        # Row 2: WIRING.md cumulative bar (D3, D5, D6)
        (5.0, 3.95, "Zone 1 Active (≤ 100 mm)\n[ ● D3 ON  |  ○ D5 OFF  |  ○ D6 OFF ]", "#7F1D1D", "#FEF2F2"),
        (15.0, 3.95, "Zones 1+2 Active (≤ 200 mm)\n[ ● D3 ON  |  ● D5 ON   |  ○ D6 OFF ]", "#78350F", "#FFFBEB"),
        (25.0, 3.95, "Zones 1+2+3 Active (≤ 300 mm)\n[ ● D3 ON  |  ● D5 ON   |  ● D6 ON  ]", "#1E293B", "#F8FAFC"),
        (37.5, 3.95, "Out of Range (> 300 mm)\n[ ○ D3 OFF |  ○ D5 OFF  |  ○ D6 OFF ]", "#064E3B", "#ECFDF5"),

        # Row 3: Servo in ultrasonic_distance_triggers.ino
        (5.0, 2.95, "myservo.write(30)\nDeflects to 30° Alert Angle", "#991B1B", "#FEF2F2"),
        (15.0, 2.95, "myservo.write(90)\nMoves to 90° Neutral Center", "#92400E", "#FFFBEB"),
        (25.0, 2.95, "myservo.write(90)\nHolds at 90° Center", "#334155", "#F8FAFC"),
        (37.5, 2.95, "myservo.write(90)\nHolds Stationary at 90°", "#065F46", "#ECFDF5"),

        # Row 4: Servo in ultrasonic_servo_led.ino
        (5.0, 1.85, "CONTINUOUS SWEEP 0° ↔ 180°\nsweepAngle += ±10° / loop (450 ms)\nFull-Range Active Scan", "#991B1B", "#FEF2F2"),
        (15.0, 1.85, "myservo.write(180)\nMoves to SERVO_MAX (180°)", "#92400E", "#FFFBEB"),
        (25.0, 1.85, "myservo.write(90)\nHolds at 90° Midpoint", "#334155", "#F8FAFC"),
        (37.5, 1.85, "myservo.write(90)\nHolds at 90° Midpoint", "#065F46", "#ECFDF5"),
    ]

    for xc, yc, txt, edge_c, face_c in cell_data:
        w = 8.8 if xc < 30 else 13.5
        box = patches.FancyBboxPatch(
            (xc - w / 2.0, yc - 0.36), w, 0.72,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor=face_c, edgecolor=edge_c, lw=1.2
        )
        ax_zones.add_patch(box)
        txt_col = "#FFFFFF" if face_c in ("#991B1B", "#92400E", "#065F46") else edge_c
        ax_zones.text(xc, yc, txt, ha="center", va="center", fontsize=8.3, fontweight="bold", color=txt_col)

    # Row 5: Linear Distance Display Bar across 0..45 cm (showing 0000 to 0628 mm kinematic mapping)
    lin_bar = patches.FancyBboxPatch(
        (0.2, 0.14), 44.6, 0.82,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor="#EFF6FF", edgecolor="#2563EB", lw=1.5
    )
    ax_zones.add_patch(lin_bar)
    ax_zones.text(
        22.5, 0.55,
        "28BYJ-48 Stepper (Pins D9–D12, 10 ms/step, 2048 steps/rev) + 50 mm Arm Radius  →  "
        "1 Rev = 2π(50) = 314.16 mm (31.4 cm / 12.37 in)  |  2 Revs = 0628 mm (62.8 cm / 24.72 in)\n"
        "Multiplexed 4-Digit 7-Segment Display Readout: [ 0 0 0 0 ] mm  ↔  [ 0 3 1 4 ] mm (Rev 1)  ↔  [ 0 6 2 8 ] mm (Rev 2 Max, Pause 2000 ms & Reverse)",
        ha="center", va="center", fontsize=8.6, fontweight="bold", color="#1E3A8A"
    )

    # Marker for 1 Revolution = 31.42 cm on the spatial axis
    ax_zones.axvline(31.416, ymin=0.02, ymax=0.20, color="#1D4ED8", lw=2.2, linestyle="-")
    ax_zones.plot(31.416, 1.02, marker="v", color="#1D4ED8", markersize=8)
    ax_zones.text(31.416, 1.06, "1 Rev = 314 mm (31.4 cm)", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#1D4ED8")

    # Configure X-axis ticks with cm, mm, and inches
    xticks = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45]
    xtick_labels = [
        f"{x} cm\n({x*10} mm)\n[{x/2.54:.1f} in]" for x in xticks
    ]
    ax_zones.set_xticks(xticks)
    ax_zones.set_xticklabels(xtick_labels, fontsize=8.5, fontweight="bold")
    ax_zones.set_yticks([])
    ax_zones.set_xlabel("Target Distance from Sensor / Linear Travel Distance (cm  |  mm  |  inches)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax_zones.spines["top"].set_visible(False)
    ax_zones.spines["right"].set_visible(False)
    ax_zones.spines["left"].set_visible(False)

    out_path_1 = os.path.join(OUT_DIR_1, "ultrasonic_distance_zones_and_timing.png")
    out_path_2 = os.path.join(OUT_DIR_2, "ultrasonic_distance_zones_and_timing.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


def generate_motor_stepper_diagram():
    fig = plt.figure(figsize=(16, 11.5), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.05, 1.25], hspace=0.30, left=0.05, right=0.96, top=0.91, bottom=0.06)

    fig.suptitle(
        "Bidirectional Motor H-Bridge Truth Table & 28BYJ-48 Stepper Kinematic Control Profiles",
        fontsize=16, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Scope: motor_bidirectional.ino  |  motor_script_fixed.ino  |  stepper_360_each_way.ino  |  stepper_3_revs_each_way.ino  |  mech_lab_4_motor_rotation.ino",
        ha="center", va="center", fontsize=10.5, color="#475569", style="italic"
    )

    # =========================================================================
    # TOP PANEL: H-Bridge / Driver Truth Table & Angular Velocity Timeline
    # =========================================================================
    gs_top = gs[0].subgridspec(1, 2, width_ratios=[1.05, 1.45], wspace=0.18)
    ax_table = fig.add_subplot(gs_top[0])
    ax_vel = fig.add_subplot(gs_top[1])

    ax_table.axis("off")
    ax_table.set_title(
        "A1. Bidirectional H-Bridge & ULN2003 Driver State Table",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    # Render clean structured table using matplotlib patches
    col_headers = ["Operating Mode", "ENA", "IN1", "IN2", "ULN2003 (D9–D12)", "Rotor State"]
    col_widths = [0.23, 0.09, 0.09, 0.09, 0.25, 0.25]
    col_x = np.cumsum([0.0] + col_widths[:-1])

    rows_data = [
        ("Forward (CW)\ndir = +1", "HIGH\n(PWM)", "HIGH\n(1)", "LOW\n(0)", "Phase 0 → 7 (Half)\nPhase 0 → 3 (Wave)", "+14.65 RPM\n(+87.9°/s CW)", "#DBEAFE", "#1E40AF"),
        ("Coast / Dwell\nallPinsLow()", "LOW\n(0)", "X\n(0)", "X\n(0)", "D9=0, D10=0,\nD11=0, D12=0", "0 RPM (Freewheel)\nPAUSE = 2000 ms", "#FEF3C7", "#92400E"),
        ("Reverse (CCW)\ndir = -1", "HIGH\n(PWM)", "LOW\n(0)", "HIGH\n(1)", "Phase 7 → 0 (Half)\nPhase 3 → 0 (Wave)", "-14.65 RPM\n(-87.9°/s CCW)", "#FCE7F3", "#9D174D"),
        ("Active Brake\n(H-Bridge)", "HIGH\n(1)", "HIGH\n(1)", "HIGH\n(1)", "Single Phase Held\n(Detent Hold)", "0 RPM\n(Locked / Damped)", "#F1F5F9", "#334155"),
    ]

    # Draw Table Header
    y_top = 0.88
    h_hdr = 0.11
    for cx, cw, h_text in zip(col_x, col_widths, col_headers):
        rect = patches.Rectangle((cx, y_top), cw, h_hdr, facecolor="#1E293B", edgecolor="#CBD5E1", lw=1.0, transform=ax_table.transAxes)
        ax_table.add_patch(rect)
        ax_table.text(cx + cw / 2.0, y_top + h_hdr / 2.0, h_text, ha="center", va="center", fontsize=8.3, fontweight="bold", color="#FFFFFF", transform=ax_table.transAxes)

    # Draw Table Rows
    row_h = 0.18
    for idx, (m_txt, ena_txt, in1_txt, in2_txt, uln_txt, rot_txt, bg_c, txt_c) in enumerate(rows_data):
        yr = y_top - (idx + 1) * row_h
        vals = [m_txt, ena_txt, in1_txt, in2_txt, uln_txt, rot_txt]
        for c_i, (cx, cw, val) in enumerate(zip(col_x, col_widths, vals)):
            cell_bg = bg_c if c_i in (0, 4, 5) else "#FFFFFF"
            rect = patches.Rectangle((cx, yr), cw, row_h, facecolor=cell_bg, edgecolor="#CBD5E1", lw=1.0, transform=ax_table.transAxes)
            ax_table.add_patch(rect)
            fw = "bold" if c_i in (0, 1, 2, 3) else "normal"
            fc = txt_c if c_i in (0, 5) else "#0F172A"
            ax_table.text(cx + cw / 2.0, yr + row_h / 2.0, val, ha="center", va="center", fontsize=8.0, fontweight=fw, color=fc, transform=ax_table.transAxes)

    # Footer note below table
    ax_table.text(
        0.5, 0.06,
        " Kinematic Rate: delayValue = 2 ms/step  →  500 steps/s  ÷  2048 steps/rev = 0.2441 rev/s = 14.65 RPM (4.096 s/rev)",
        ha="center", va="center", fontsize=8.4, fontweight="bold", color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#E2E8F0", edgecolor="#94A3B8"),
        transform=ax_table.transAxes
    )

    # Top Right: Angular Velocity & Direction Timeline
    ax_vel.set_title(
        "A2. Angular Velocity ω(t) & Reversal Dwell Timeline (motor_script_fixed.ino vs. motor_bidirectional.ino)",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    # Construct piecewise velocity profile for 3-rev bidirectional cycle (28.576 s)
    t_3rev = [0, 0, 12.288, 12.288, 14.288, 14.288, 26.576, 26.576, 28.576]
    w_3rev = [0, 14.65, 14.65, 0, 0, -14.65, -14.65, 0, 0]

    # Construct piecewise velocity profile for 1-rev cycle (motor_bidirectional.ino: 12.192 s/cycle)
    t_1rev = [0, 0, 4.096, 4.096, 6.096, 6.096, 10.192, 10.192, 12.192,
              12.192, 16.288, 16.288, 18.288, 18.288, 22.384, 22.384, 24.384]
    w_1rev = [0, 14.65, 14.65, 0, 0, -14.65, -14.65, 0, 0,
              14.65, 14.65, 0, 0, -14.65, -14.65, 0, 0]

    ax_vel.plot(t_3rev, w_3rev, color="#1D4ED8", lw=2.6, label="motor_script_fixed.ino / mech_lab_4 (3 Revs CW → 2s Pause → 3 Revs CCW)")
    ax_vel.fill_between(t_3rev, 0, w_3rev, color="#93C5FD", alpha=0.28)

    ax_vel.plot(t_1rev, w_1rev, color="#D97706", lw=2.0, linestyle="--", label="motor_bidirectional.ino (1 Rev CW → 2s Pause → 1 Rev CCW, stops at stop_turn=3)")

    ax_vel.axhline(0, color="#475569", lw=1.1)

    # Mark Serial.println(turnCounter) events at 4.096, 8.192, 12.288s
    rev_times_cw = [(4.096, "Rev 1\nSerial: '1'"), (8.192, "Rev 2\nSerial: '2'"), (12.288, "Rev 3\nSerial: '3'")]
    for rt, rlbl in rev_times_cw:
        ax_vel.plot(rt, 14.65, marker="o", color="#1E3A8A", markersize=6, zorder=5)
        ax_vel.annotate(
            rlbl, xy=(rt, 14.65), xytext=(rt - 0.8, 17.8),
            fontsize=7.8, fontweight="bold", color="#1E3A8A",
            arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=1.0)
        )

    rev_times_ccw = [(18.384, "Rev 1\nSerial: '1'"), (22.480, "Rev 2\nSerial: '2'"), (26.576, "Rev 3\nSerial: '3'")]
    for rt, rlbl in rev_times_ccw:
        ax_vel.plot(rt, -14.65, marker="o", color="#9D174D", markersize=6, zorder=5)
        ax_vel.annotate(
            rlbl, xy=(rt, -14.65), xytext=(rt - 0.8, -20.5),
            fontsize=7.8, fontweight="bold", color="#9D174D",
            arrowprops=dict(arrowstyle="->", color="#9D174D", lw=1.0)
        )

    # Annotate Pause windows
    ax_vel.annotate(
        "allPinsLow()\n2000 ms Dwell\n(dir: +1 → -1)",
        xy=(13.288, 0), xytext=(11.5, -8.5),
        ha="center", fontsize=8.2, fontweight="bold", color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF3C7", edgecolor="#F59E0B")
    )

    ax_vel.set_xlim(-0.5, 29.5)
    ax_vel.set_ylim(-23.5, 23.5)
    ax_vel.set_yticks([-14.65, 0, 14.65])
    ax_vel.set_yticklabels(["-14.65 RPM\n(dir = -1 CCW)", "0 RPM\n(Coils LOW)", "+14.65 RPM\n(dir = +1 CW)"], fontsize=8.5, fontweight="bold")
    ax_vel.set_xlabel("Time (seconds)  [delayValue = 2 ms/step, 2048 steps/rev = 4.096 s/rev]", fontsize=9.5, fontweight="bold")
    ax_vel.grid(True, linestyle=":", alpha=0.5)
    ax_vel.legend(loc="upper right", fontsize=8.2, framealpha=0.95)
    ax_vel.spines["top"].set_visible(False)
    ax_vel.spines["right"].set_visible(False)

    # =========================================================================
    # BOTTOM PANEL: Stepper Position Profiles (±360° vs ±1080°) & Coil Matrix
    # =========================================================================
    gs_bot = gs[1].subgridspec(1, 2, width_ratios=[1.40, 1.10], wspace=0.18)
    ax_pos = fig.add_subplot(gs_bot[0])
    ax_coil = fig.add_subplot(gs_bot[1])

    ax_pos.set_title(
        "B1. Cumulative Angular Position θ(t): stepper_360_each_way (±360°) vs. stepper_3_revs_each_way (±1080°)",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    # 3-rev position profile (0 -> +1080 deg -> hold 2s -> 0 deg -> hold 2s)
    t_pos_3rev = [0.0, 12.288, 14.288, 26.576, 28.576]
    theta_3rev = [0.0, 1080.0, 1080.0, 0.0, 0.0]

    # 1-rev position profile repeated over 2.3 cycles to compare on same time axis
    t_pos_1rev = [
        0.0, 4.096, 6.096, 10.192, 12.192,
        16.288, 18.288, 22.384, 24.384, 28.480
    ]
    theta_1rev = [
        0.0, 360.0, 360.0, 0.0, 0.0,
        360.0, 360.0, 0.0, 0.0, 360.0
    ]

    ax_pos.plot(t_pos_3rev, theta_3rev, color="#059669", lw=3.0, label="stepper_3_revs_each_way.ino & mech_lab_4 (±1080° / 6144 steps)")
    ax_pos.fill_between(t_pos_3rev, 0, theta_3rev, color="#6EE7B7", alpha=0.22)

    ax_pos.plot(t_pos_1rev, theta_1rev, color="#7C3AED", lw=2.4, linestyle="-.", label="stepper_360_each_way.ino & motor_bidirectional.ino (±360° / 2048 steps)")
    ax_pos.fill_between(t_pos_1rev, 0, theta_1rev, color="#C4B5FD", alpha=0.22)

    # Reference horizontal lines for 1, 2, 3 revolutions
    for deg, rev_lbl in [(360, "1 Rev = 360° (2048 steps)"), (720, "2 Revs = 720° (4096 steps | 628 mm in linear_distance_display)"), (1080, "3 Revs = 1080° (6144 steps)")]:
        ax_pos.axhline(deg, color="#64748B", linestyle="--", lw=0.9, alpha=0.7)
        ax_pos.text(0.4, deg + 22, rev_lbl, fontsize=8.0, fontweight="bold", color="#334155")

    # Highlight plateau regions
    ax_pos.annotate(
        "3-Rev Peak Dwell (+1080°)\nallPinsLow() for 2000 ms\n(12.29 s → 14.29 s)",
        xy=(13.288, 1080), xytext=(15.5, 960),
        fontsize=8.5, fontweight="bold", color="#065F46",
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.4),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#ECFDF5", edgecolor="#10B981")
    )

    ax_pos.annotate(
        "1-Rev Peak Dwell (+360°)\nallPinsLow() for 2000 ms\n(4.10 s → 6.10 s)",
        xy=(5.096, 360), xytext=(6.8, 500),
        fontsize=8.5, fontweight="bold", color="#5B21B6",
        arrowprops=dict(arrowstyle="->", color="#7C3AED", lw=1.4),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F5F3FF", edgecolor="#8B5CF6")
    )

    ax_pos.set_xlim(0, 29.0)
    ax_pos.set_ylim(-60, 1240)
    ax_pos.set_yticks([0, 360, 720, 1080])
    ax_pos.set_yticklabels(["0°\n(0 steps)", "360°\n(2048 steps)", "720°\n(4096 steps)", "1080°\n(6144 steps)"], fontsize=8.5, fontweight="bold")
    ax_pos.set_xlabel("Elapsed Time (seconds)", fontsize=9.5, fontweight="bold")
    ax_pos.set_ylabel("Angular Position θ (degrees / steps)", fontsize=9.5, fontweight="bold")
    ax_pos.grid(True, linestyle=":", alpha=0.5)
    ax_pos.legend(loc="upper left", fontsize=8.3, framealpha=0.95)
    ax_pos.spines["top"].set_visible(False)
    ax_pos.spines["right"].set_visible(False)

    # Bottom Right: 4-Coil Excitation Phase Sequence Matrix (8-Step Half-Step & 4-Step Full-Step Wave Drive)
    ax_coil.set_title(
        "B2. 28BYJ-48 4-Coil Excitation Matrix (ULN2003 Pins D9–D12)",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )
    ax_coil.axis("off")

    half_step_seq = [
        [1, 0, 0, 0],
        [1, 1, 0, 0],
        [0, 1, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 1, 0],
        [0, 0, 1, 1],
        [0, 0, 0, 1],
        [1, 0, 0, 1],
    ]
    wave_seq = [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
    ]

    pin_labels = ["IN1 (Pin D9)", "IN2 (Pin D10)", "IN3 (Pin D11)", "IN4 (Pin D12)"]

    # Sub-section 1: 8-Phase Half-Step Matrix
    ax_coil.text(
        0.02, 0.95,
        "1. 8-Step Half-Step Sequence (STEP_SEQ[8][4]) — Used in stepper_360, stepper_3_revs, motor_bidirectional",
        fontsize=8.7, fontweight="bold", color="#1E3A8A", transform=ax_coil.transAxes
    )

    x0_mat = 0.22
    w_cell = 0.092
    h_cell = 0.072
    y_top_half = 0.84

    # Phase headers 0..7
    for p_idx in range(8):
        cx = x0_mat + p_idx * w_cell
        hdr = patches.Rectangle((cx, y_top_half), w_cell, 0.065, facecolor="#1E293B", edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
        ax_coil.add_patch(hdr)
        ax_coil.text(cx + w_cell / 2.0, y_top_half + 0.0325, f"Ph {p_idx}", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", transform=ax_coil.transAxes)

    for r_idx, p_lbl in enumerate(pin_labels):
        yr = y_top_half - (r_idx + 1) * h_cell
        # Pin label box
        lbl_rect = patches.Rectangle((0.02, yr), x0_mat - 0.02, h_cell, facecolor="#F1F5F9", edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
        ax_coil.add_patch(lbl_rect)
        ax_coil.text(0.02 + (x0_mat - 0.02) / 2.0, yr + h_cell / 2.0, p_lbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0F172A", transform=ax_coil.transAxes)

        for p_idx in range(8):
            val = half_step_seq[p_idx][r_idx]
            cx = x0_mat + p_idx * w_cell
            bg = "#2563EB" if val == 1 else "#FFFFFF"
            fg = "#FFFFFF" if val == 1 else "#94A3B8"
            c_rect = patches.Rectangle((cx, yr), w_cell, h_cell, facecolor=bg, edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
            ax_coil.add_patch(c_rect)
            ax_coil.text(cx + w_cell / 2.0, yr + h_cell / 2.0, "HIGH (1)" if val else "LOW (0)", ha="center", va="center", fontsize=7.2, fontweight="bold", color=fg, transform=ax_coil.transAxes)

    # Sub-section 2: 4-Phase Wave-Drive Matrix
    ax_coil.text(
        0.02, 0.46,
        "2. 4-Step Full-Step Wave Drive (Single Coil) — Used in motor_script_fixed, mech_lab_4, linear_distance_display",
        fontsize=8.7, fontweight="bold", color="#065F46", transform=ax_coil.transAxes
    )

    y_top_wave = 0.36
    w_wave_cell = 0.184
    for p_idx in range(4):
        cx = x0_mat + p_idx * w_wave_cell
        hdr = patches.Rectangle((cx, y_top_wave), w_wave_cell, 0.065, facecolor="#065F46", edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
        ax_coil.add_patch(hdr)
        ax_coil.text(cx + w_wave_cell / 2.0, y_top_wave + 0.0325, f"Phase {p_idx} (step % 4)", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", transform=ax_coil.transAxes)

    for r_idx, p_lbl in enumerate(pin_labels):
        yr = y_top_wave - (r_idx + 1) * h_cell
        lbl_rect = patches.Rectangle((0.02, yr), x0_mat - 0.02, h_cell, facecolor="#F1F5F9", edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
        ax_coil.add_patch(lbl_rect)
        ax_coil.text(0.02 + (x0_mat - 0.02) / 2.0, yr + h_cell / 2.0, p_lbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0F172A", transform=ax_coil.transAxes)

        for p_idx in range(4):
            val = wave_seq[p_idx][r_idx]
            cx = x0_mat + p_idx * w_wave_cell
            bg = "#059669" if val == 1 else "#FFFFFF"
            fg = "#FFFFFF" if val == 1 else "#94A3B8"
            c_rect = patches.Rectangle((cx, yr), w_wave_cell, h_cell, facecolor=bg, edgecolor="#CBD5E1", lw=0.9, transform=ax_coil.transAxes)
            ax_coil.add_patch(c_rect)
            ax_coil.text(cx + w_wave_cell / 2.0, yr + h_cell / 2.0, "HIGH (1)" if val else "LOW (0)", ha="center", va="center", fontsize=7.8, fontweight="bold", color=fg, transform=ax_coil.transAxes)

    ax_coil.text(
        0.49, 0.02,
        "Direction Reversal Logic:  CW (dir = +1): phase = 0 → 1 → 2 → 3   |   CCW (dir = -1): phase = (4 - 1 - (stepCounter % 4)) % 4  →  3 → 2 → 1 → 0",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color="#334155", transform=ax_coil.transAxes
    )

    out_path_1 = os.path.join(OUT_DIR_1, "motor_and_stepper_control_profiles.png")
    out_path_2 = os.path.join(OUT_DIR_2, "motor_and_stepper_control_profiles.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


if __name__ == "__main__":
    generate_ultrasonic_diagram()
    generate_motor_stepper_diagram()
