import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Set global matplotlib styling for clean engineering aesthetic
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.facecolor": "#F8FAFC",
    "axes.facecolor": "#FFFFFF",
})

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\labs-core-kyleauto"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\labs-core-kyleauto"
os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


def draw_box(ax, x, y, w, h, title, lines, bg="#F1F5F9", edge="#475569", title_bg="#1E293B", title_color="#FFFFFF", fontsize=8.0):
    """Draws a titled engineering card in axes-relative or data coordinates."""
    rect = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor=bg, edgecolor=edge, linewidth=1.2, zorder=2
    )
    ax.add_patch(rect)
    header_h = min(h * 0.24, 0.085)
    header = patches.FancyBboxPatch(
        (x, y + h - header_h), w, header_h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor=title_bg, edgecolor=edge, linewidth=1.0, zorder=3
    )
    ax.add_patch(header)
    ax.text(
        x + w / 2, y + h - header_h / 2, title,
        ha="center", va="center", color=title_color,
        fontsize=fontsize + 0.5, fontweight="bold", zorder=4
    )
    body_top = y + h - header_h - 0.02
    body_h = h - header_h - 0.03
    n = len(lines)
    for idx, line in enumerate(lines):
        ly = body_top - (idx + 0.5) * (body_h / max(n, 1))
        ax.text(
            x + 0.018, ly, line,
            ha="left", va="center", color="#0F172A",
            fontsize=fontsize, zorder=4
        )


def generate_core_labs_1_to_3():
    fig = plt.figure(figsize=(18, 13.5), dpi=180)
    fig.patch.set_facecolor("#F8FAFC")

    # Main title banner
    fig.suptitle(
        "Core Mechatronics Labs 1–3: Execution Logic, Pin Activation Timelines & Bug-Fix Evolution",
        fontsize=15, fontweight="bold", color="#0F172A", y=0.982
    )
    fig.text(
        0.5, 0.958,
        "Lab 1 (mech_lab_final)  •  Lab 2 (mech_design_lab_2_pt2_final)  •  Lab 3 (mech_design_lab_3 vs. forloop)",
        ha="center", va="center", fontsize=10.5, color="#475569", style="italic"
    )

    outer_gs = GridSpec(
        3, 2, figure=fig,
        width_ratios=[1.08, 1.32],
        height_ratios=[1.0, 1.05, 1.05],
        hspace=0.32, wspace=0.16,
        left=0.04, right=0.97, top=0.93, bottom=0.045
    )

    # =========================================================================
    # PANEL 1 LEFT: Lab 1 Variant Evolution & Architecture
    # =========================================================================
    ax1_left = fig.add_subplot(outer_gs[0, 0])
    ax1_left.set_xlim(0, 1)
    ax1_left.set_ylim(0, 1)
    ax1_left.axis("off")
    ax1_left.set_title(
        "PANEL 1A — Lab 1 (mech_lab_final): Two-Track Bug-Fix Evolution",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    # Track A row
    ax1_left.text(0.01, 0.92, "Track A: Digital Buttons & 3-LED State Logic", fontsize=9.0, fontweight="bold", color="#1E293B")
    draw_box(
        ax1_left, 0.01, 0.54, 0.29, 0.34,
        "mech_lab_alternative",
        [
            "• FAILS COMPILE",
            "• Typo: button2pin vs Pin",
            "• Case: High vs HIGH",
            "• Empty 3rd LED branch {}"
        ],
        bg="#FEF2F2", edge="#DC2626", title_bg="#B91C1C", fontsize=7.6
    )
    ax1_left.annotate("", xy=(0.34, 0.71), xytext=(0.305, 0.71),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax1_left, 0.345, 0.54, 0.30, 0.34,
        "mech_lab_1_finished",
        [
            "• COMPILES (Blocking)",
            "• Pins: Btn D2,D3 -> D13,12,11",
            "• 500 ms blocking delay()",
            "• Quirk: Double-blink on both"
        ],
        bg="#FFFBEB", edge="#D97706", title_bg="#B45309", fontsize=7.6
    )
    ax1_left.annotate("", xy=(0.685, 0.71), xytext=(0.65, 0.71),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax1_left, 0.69, 0.54, 0.30, 0.34,
        "mech_lab_1_ (Refactored FSM)",
        [
            "• INPUT_PULLUP (D2, D7)",
            "• Falling-edge (HIGH->LOW)",
            "• Modulo: (currentLED+1)%3",
            "• Array {13,12,4} + D7 Reset"
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.6
    )

    # Track B row
    ax1_left.text(0.01, 0.44, "Track B: Potentiometer (A0) & 4-Channel PWM Threshold Control (D3, D5, D6, D9)",
                  fontsize=9.0, fontweight="bold", color="#1E293B")
    draw_box(
        ax1_left, 0.01, 0.04, 0.45, 0.36,
        "mech-design-lab-fail.ino (Incomplete)",
        [
            "• Fades Red (D3) & Blue (D5) 0 <-> 204 (4V max)",
            "• Pot A0 maps to pulseDelay (5–100 ms)",
            "• Green (D6) & Yellow (D9) hardcoded to 0 (OFF)",
            "• Missing 4.0V comparator & alternating flasher"
        ],
        bg="#FFF7ED", edge="#EA580C", title_bg="#C2410C", fontsize=7.6
    )
    ax1_left.annotate("", xy=(0.525, 0.22), xytext=(0.47, 0.22),
                      arrowprops=dict(arrowstyle="->", lw=2.0, color="#1E3A8A"))
    draw_box(
        ax1_left, 0.53, 0.04, 0.46, 0.36,
        "mech_lab_final.ino (Final 4V Comparator)",
        [
            "• ADC Threshold: round(4.0/5.0 * 1023) = 819",
            "• V_A0 < 4.0V: Green (D6)=255, R/B/Y=0",
            "• V_A0 >= 4.0V: Yellow (D9)=255, Green (D6)=0",
            "• Non-blocking millis() Red/Blue 250 ms toggle"
        ],
        bg="#EFF6FF", edge="#2563EB", title_bg="#1D4ED8", fontsize=7.6
    )

    # =========================================================================
    # PANEL 1 RIGHT: Lab 1 Signal & Pin Activation Timeline
    # =========================================================================
    ax1_right = fig.add_subplot(outer_gs[0, 1])
    ax1_right.set_title(
        "PANEL 1B — Lab 1 (mech_lab_final.ino): 4.0V Threshold & Non-Blocking PWM Timeline",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    t1 = np.linspace(0, 1.5, 1500)
    # Potentiometer voltage ramps from 2.2V to 4.7V, crossing 4.0V at t = 0.50 s
    v_pot = np.piecewise(
        t1,
        [t1 < 0.5, (t1 >= 0.5) & (t1 < 1.25), t1 >= 1.25],
        [lambda x: 2.4 + 3.2 * x, lambda x: 4.0 + 0.6 * (x - 0.5), lambda x: 4.45 - 3.8 * (x - 1.25)]
    )
    # Crosses below 4.0V at t = 1.25 + (0.45/3.8) = 1.368 s
    above_4v = v_pot >= 4.0

    # Signals normalized into stacked lanes
    # Lanes: y=4: A0 (V), y=3: Green D6, y=2: Yellow D9, y=1: Red D3, y=0: Blue D5
    green_sig = np.where(~above_4v, 0.8, 0.0)
    yellow_sig = np.where(above_4v, 0.8, 0.0)
    # Red and Blue alternate every 0.25 s while above_4v
    phase_idx = np.floor((t1 - 0.5) / 0.25).astype(int)
    red_sig = np.where(above_4v & (phase_idx % 2 == 0), 0.8, 0.0)
    blue_sig = np.where(above_4v & (phase_idx % 2 == 1), 0.8, 0.0)

    # Background regime shading
    ax1_right.axvspan(0.0, 0.5, color="#ECFDF5", alpha=0.7, label="V < 4.0V (ADC < 819)")
    ax1_right.axvspan(0.5, 1.368, color="#EFF6FF", alpha=0.7, label="V >= 4.0V (ADC >= 819)")
    ax1_right.axvspan(1.368, 1.5, color="#ECFDF5", alpha=0.7)
    ax1_right.axvline(0.5, color="#DC2626", linestyle="--", lw=1.3)
    ax1_right.axvline(1.368, color="#059669", linestyle="--", lw=1.3)

    # Plot lanes
    v_norm = (v_pot - 2.0) / 3.2 * 0.85 + 4.0
    ax1_right.plot(t1, v_norm, color="#7C3AED", lw=2.0)
    ax1_right.axhline(4.0 + (4.0 - 2.0) / 3.2 * 0.85, color="#7C3AED", linestyle=":", lw=1.0)
    ax1_right.text(0.02, 4.62, "A0 Potentiometer (V_in vs 4.0V / ADC 819)", fontsize=7.8, fontweight="bold", color="#5B21B6")

    ax1_right.fill_between(t1, 3.0, 3.0 + green_sig, color="#10B981", alpha=0.45, step="post")
    ax1_right.plot(t1, 3.0 + green_sig, color="#047857", lw=1.6)

    ax1_right.fill_between(t1, 2.0, 2.0 + yellow_sig, color="#F59E0B", alpha=0.45, step="post")
    ax1_right.plot(t1, 2.0 + yellow_sig, color="#B45309", lw=1.6)

    ax1_right.fill_between(t1, 1.0, 1.0 + red_sig, color="#EF4444", alpha=0.45, step="post")
    ax1_right.plot(t1, 1.0 + red_sig, color="#B91C1C", lw=1.6)

    ax1_right.fill_between(t1, 0.0, 0.0 + blue_sig, color="#3B82F6", alpha=0.45, step="post")
    ax1_right.plot(t1, 0.0 + blue_sig, color="#1D4ED8", lw=1.6)

    ax1_right.set_yticks([0.4, 1.4, 2.4, 3.4, 4.4])
    ax1_right.set_yticklabels(["Blue (D5)\nPWM", "Red (D3)\nPWM", "Yellow (D9)\nPWM", "Green (D6)\nPWM", "Pot (A0)\n2–5V"], fontsize=8.0, fontweight="bold")
    ax1_right.set_xlim(0, 1.5)
    ax1_right.set_ylim(-0.15, 5.05)
    ax1_right.set_xlabel("Time (seconds) — 10 ms ADC poll loop + 250 ms millis() flash toggle", fontsize=8.5)
    ax1_right.text(0.25, 3.42, "Green ON (255)", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#065F46")
    ax1_right.text(0.93, 2.42, "Yellow Steady ON (255)", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#92400E")
    ax1_right.text(0.625, 1.42, "250ms", ha="center", va="center", fontsize=7.2, color="#991B1B", fontweight="bold")
    ax1_right.text(0.875, 0.42, "250ms", ha="center", va="center", fontsize=7.2, color="#1E40AF", fontweight="bold")
    ax1_right.text(0.51, 4.82, "Cross >= 4.0V (ADC 819)", fontsize=7.8, fontweight="bold", color="#DC2626")

    # =========================================================================
    # PANEL 2 LEFT: Lab 2 Multi-Part & Ultrasonic Servo Evolution
    # =========================================================================
    ax2_left = fig.add_subplot(outer_gs[1, 0])
    ax2_left.set_xlim(0, 1)
    ax2_left.set_ylim(0, 1)
    ax2_left.axis("off")
    ax2_left.set_title(
        "PANEL 2A — Lab 2 (mech_design_lab_2_pt2_final): Subsystem A & B Progression",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    ax2_left.text(0.01, 0.93, "Subsystem A: 4-LED PWM & Potentiometer Progression (D3, D5, D6, D9)",
                  fontsize=9.0, fontweight="bold", color="#1E293B")
    draw_box(
        ax2_left, 0.01, 0.56, 0.30, 0.33,
        "lab2-pt2 (Open-Loop)",
        [
            "• All 4 LEDs pulse in unison",
            "• Triangle wave 0 <-> 204",
            "• Capped at 4.0V (PWM 204)",
            "• fadeAmount=5, delay=30ms"
        ],
        bg="#F1F5F9", edge="#64748B", title_bg="#334155", fontsize=7.5
    )
    ax2_left.annotate("", xy=(0.345, 0.72), xytext=(0.315, 0.72),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax2_left, 0.35, 0.56, 0.30, 0.33,
        "lab2-pt3 (Proportional)",
        [
            "• Reads Potentiometer A0",
            "• map(0..1023 -> 0..255)",
            "• Scales all 4 LEDs linearly",
            "• Full 0.0–5.0V range"
        ],
        bg="#EFF6FF", edge="#3B82F6", title_bg="#1D4ED8", fontsize=7.5
    )
    ax2_left.annotate("", xy=(0.685, 0.72), xytext=(0.655, 0.72),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax2_left, 0.69, 0.56, 0.30, 0.33,
        "lab_2_pt1 (Hybrid)",
        [
            "• Yellow (D9): linear dimmer",
            "• Comparator at ADC 819 (4V)",
            "• <4V: Green (D6) ON",
            "• >=4V: Red/Blue 250ms alt"
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.5
    )

    ax2_left.text(0.01, 0.45, "Subsystem B: HC-SR04 Ultrasonic (D12/D13) + Servo (D9) + Traffic LEDs (D2, D3, D4)",
                  fontsize=9.0, fontweight="bold", color="#1E293B")
    draw_box(
        ax2_left, 0.01, 0.04, 0.30, 0.37,
        "pt_2_incomplete",
        [
            "• FAILS COMPILE (Line 74)",
            "• myservo.write(0, 180);",
            "  (invalid 2-arg call)",
            "• Inverted >30cm (180°) vs",
            "  10-20cm (90°) angles"
        ],
        bg="#FEF2F2", edge="#DC2626", title_bg="#B91C1C", fontsize=7.5
    )
    ax2_left.annotate("", xy=(0.345, 0.22), xytext=(0.315, 0.22),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax2_left, 0.35, 0.04, 0.30, 0.37,
        "pt2_incomplete_2",
        [
            "• COMPILES (Syntax Fixed)",
            "• Fixes Zone 2 -> 180°",
            "  and Zone 4 -> 90°",
            "• BUG: Zone 1 (<10cm) holds",
            "  static 90° (no sweep)"
        ],
        bg="#FFFBEB", edge="#D97706", title_bg="#B45309", fontsize=7.5
    )
    ax2_left.annotate("", xy=(0.685, 0.22), xytext=(0.655, 0.22),
                      arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"))
    draw_box(
        ax2_left, 0.69, 0.04, 0.30, 0.37,
        "pt2_final (Complete)",
        [
            "• Adds stateful sweepAngle",
            "  & sweepStep (±10°/tick)",
            "• Zone 1 (<10cm): Red blinks",
            "  + sweeps 0° <-> 180°",
            "• Loop delay(450) sets pace"
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.5
    )

    # =========================================================================
    # PANEL 2 RIGHT: Lab 2 4-Zone Ultrasonic Distance & Servo Response
    # =========================================================================
    ax2_right = fig.add_subplot(outer_gs[1, 1])
    ax2_right.set_title(
        "PANEL 2B — Lab 2 (mech_design_lab_2_pt2_final.ino): 4-Zone Ultrasonic & Servo Timeline",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    # 16 loop ticks (each 0.45s -> 7.2s total)
    ticks = np.arange(0, 17)
    t2 = ticks * 0.45
    # Zones across ticks:
    # Ticks 0..3 (0–1.35s): Zone 4 (>=30cm, e.g. 34cm)
    # Ticks 3..6 (1.35–2.70s): Zone 3 (20–30cm deadband, e.g. 24cm)
    # Ticks 6..10 (2.70–4.50s): Zone 2 (10–20cm warning, e.g. 14cm)
    # Ticks 10..16 (4.50–7.20s): Zone 1 (<10cm hazard, e.g. 6cm)
    dist_vals = np.array([35, 34, 32, 26, 24, 22, 16, 15, 13, 12, 7, 6, 5, 6, 7, 6, 6], dtype=float)
    servo_vals = np.array([90, 90, 90, 90, 90, 90, 180, 180, 180, 180, 180, 170, 160, 150, 140, 130, 120], dtype=float)
    green_d4 = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)
    yellow_d3 = np.array([0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)
    red_d2 = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1], dtype=float)

    ax2_right.axvspan(0.0, 1.35, color="#ECFDF5", alpha=0.65)
    ax2_right.axvspan(1.35, 2.70, color="#F1F5F9", alpha=0.85)
    ax2_right.axvspan(2.70, 4.50, color="#FFFBEB", alpha=0.75)
    ax2_right.axvspan(4.50, 7.20, color="#FEF2F2", alpha=0.75)

    for xb in [1.35, 2.70, 4.50]:
        ax2_right.axvline(xb, color="#64748B", linestyle="--", lw=1.1)

    # Normalize curves into 5 horizontal tracks
    # Track 4: Distance (0..40 cm -> 4.0..4.9)
    ax2_right.step(t2, 4.0 + (dist_vals / 40.0) * 0.85, where="post", color="#0F172A", lw=2.0)
    # Track 3: Servo Angle (0..180 deg -> 3.0..3.85)
    ax2_right.step(t2, 3.0 + (servo_vals / 180.0) * 0.85, where="post", color="#7C3AED", lw=2.0)
    # Track 2: Green LED D4
    ax2_right.step(t2, 2.0 + green_d4 * 0.75, where="post", color="#059669", lw=1.8)
    ax2_right.fill_between(t2, 2.0, 2.0 + green_d4 * 0.75, step="post", color="#10B981", alpha=0.4)
    # Track 1: Yellow LED D3
    ax2_right.step(t2, 1.0 + yellow_d3 * 0.75, where="post", color="#D97706", lw=1.8)
    ax2_right.fill_between(t2, 1.0, 1.0 + yellow_d3 * 0.75, step="post", color="#F59E0B", alpha=0.4)
    # Track 0: Red LED D2
    ax2_right.step(t2, 0.0 + red_d2 * 0.75, where="post", color="#DC2626", lw=1.8)
    ax2_right.fill_between(t2, 0.0, 0.0 + red_d2 * 0.75, step="post", color="#EF4444", alpha=0.4)

    ax2_right.set_yticks([0.38, 1.38, 2.38, 3.42, 4.42])
    ax2_right.set_yticklabels(["Red (D2)\n<10cm", "Yellow (D3)\n10–20cm", "Green (D4)\n>=30cm", "Servo (D9)\n0°–180°", "HC-SR04\nDist (cm)"], fontsize=8.0, fontweight="bold")
    ax2_right.set_xlim(0, 7.2)
    ax2_right.set_ylim(-0.15, 5.25)
    ax2_right.set_xlabel("Time (seconds) — Effective 450 ms loop period overrides 300 ms blink timer", fontsize=8.5)

    # Zone headers
    ax2_right.text(0.675, 5.02, "Zone 4: >=30cm\nGreen ON | 90°", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#065F46")
    ax2_right.text(2.025, 5.02, "Zone 3: 20–30cm\nAll OFF | 90°", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#334155")
    ax2_right.text(3.60, 5.02, "Zone 2: 10–20cm\nYellow Blink | 180°", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#92400E")
    ax2_right.text(5.85, 5.02, "Zone 1: <10cm Hazard\nRed Blink | Sweep ±10°/tick", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#991B1B")

    # =========================================================================
    # PANEL 3 LEFT: Lab 3 Architecture Comparison & Macro Cycle
    # =========================================================================
    ax3_left = fig.add_subplot(outer_gs[2, 0])
    ax3_left.set_xlim(0, 1)
    ax3_left.set_ylim(0, 1)
    ax3_left.axis("off")
    ax3_left.set_title(
        "PANEL 3A — Lab 3 (mech_design_lab_3): 28BYJ-48 Stepper Refactoring & Macro Cycle",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    draw_box(
        ax3_left, 0.01, 0.46, 0.47, 0.48,
        "mech_design_lab_3.ino (Lookup Half-Step)",
        [
            "• 8-state table STEP_SEQ[8][4] on D9..D12",
            "• Alternates 1-coil & 2-coil excitation",
            "• Modular runOneRevolution(dir = +1 / -1)",
            "• Calls allPinsLow() before 2000 ms pause",
            "  (Zero thermal dissipation during dwell)"
        ],
        bg="#EFF6FF", edge="#2563EB", title_bg="#1D4ED8", fontsize=7.6
    )
    ax3_left.annotate("<-->", xy=(0.52, 0.70), xytext=(0.485, 0.70),
                      ha="center", va="center", fontsize=9, fontweight="bold", color="#475569")
    draw_box(
        ax3_left, 0.52, 0.46, 0.47, 0.48,
        "mech_design_lab_3_forloop.ino (Wave-Drive)",
        [
            "• Compact inner loop: i == stepCounter % 4",
            "• 4-state single-coil wave drive on pins[4]",
            "• Tracks stepCounter (0 <-> 6144) & turnCounter",
            "• Holds last coil HIGH during 2000 ms pause",
            "• Logs revolutions via Serial.println(turnCounter)"
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.6
    )

    # Macro timeline bar in bottom of ax3_left
    ax3_left.text(0.01, 0.36, "Macro Motion Cycle (28.576 s Total Period @ 2 ms/step, 2048 steps/rev × 3 revs):",
                  fontsize=8.5, fontweight="bold", color="#0F172A")
    segments = [
        (0.01, 0.41, "3 Revs Forward (+6144 steps)\n12.288 s", "#DBEAFE", "#1D4ED8"),
        (0.42, 0.08, "Pause\n2.0 s", "#FEF3C7", "#B45309"),
        (0.50, 0.41, "3 Revs Reverse (-6144 steps)\n12.288 s", "#DCFCE7", "#047857"),
        (0.91, 0.08, "Pause\n2.0 s", "#FEF3C7", "#B45309"),
    ]
    for sx, sw, slabel, sbg, sedge in segments:
        r = patches.FancyBboxPatch((sx, 0.06), sw, 0.24, boxstyle="round,pad=0.005,rounding_size=0.015",
                                   facecolor=sbg, edgecolor=sedge, lw=1.2)
        ax3_left.add_patch(r)
        ax3_left.text(sx + sw / 2, 0.18, slabel, ha="center", va="center", fontsize=7.5, fontweight="bold", color=sedge)

    # =========================================================================
    # PANEL 3 RIGHT: Lab 3 Micro-Step Coil Excitation Waveform Comparison
    # =========================================================================
    ax3_right = fig.add_subplot(outer_gs[2, 1])
    ax3_right.set_title(
        "PANEL 3B — Lab 3 ULN2003 Coil Excitation: 8-Phase Half-Step vs. 4-Phase Wave-Drive",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    steps = np.arange(0, 9)
    half_seq = np.array([
        [1, 0, 0, 0],
        [1, 1, 0, 0],
        [0, 1, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 1, 0],
        [0, 0, 1, 1],
        [0, 0, 0, 1],
        [1, 0, 0, 1],
        [1, 0, 0, 0],
    ])
    wave_seq = np.array([
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [1, 0, 0, 0],
    ])

    coil_colors = ["#2563EB", "#DB2777", "#D97706", "#EA580C"]
    coil_names = ["D9 (IN1: Coil A)", "D10 (IN2: Coil B)", "D11 (IN3: Coil C)", "D12 (IN4: Coil D)"]

    for c in range(4):
        y_base = (3 - c) * 1.15
        # Left half (x = 0..8): Half-Step
        ax3_right.step(steps, y_base + half_seq[:, c] * 0.72, where="post", color=coil_colors[c], lw=1.9)
        ax3_right.fill_between(steps, y_base, y_base + half_seq[:, c] * 0.72, step="post", color=coil_colors[c], alpha=0.28)

        # Right half (x = 9.5..17.5): Wave-Drive
        steps_w = steps + 9.5
        ax3_right.step(steps_w, y_base + wave_seq[:, c] * 0.72, where="post", color=coil_colors[c], lw=1.9, linestyle="-")
        ax3_right.fill_between(steps_w, y_base, y_base + wave_seq[:, c] * 0.72, step="post", color=coil_colors[c], alpha=0.28)

    ax3_right.axvline(8.75, color="#334155", linestyle="--", lw=1.5)
    ax3_right.text(4.0, 4.42, "mech_design_lab_3.ino: 8-State Half-Step (1 & 2 Coils)",
                   ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    ax3_right.text(13.5, 4.42, "forloop.ino: 4-State Wave-Drive (i == stepCounter % 4)",
                   ha="center", va="center", fontsize=8.5, fontweight="bold", color="#047857")

    ax3_right.set_yticks([0.36, 1.51, 2.66, 3.81])
    ax3_right.set_yticklabels(["D12 (IN4)\nOrange", "D11 (IN3)\nYellow", "D10 (IN2)\nPink", "D9 (IN1)\nBlue"], fontsize=8.0, fontweight="bold")
    ax3_right.set_xticks(list(range(8)) + [9.5 + i for i in range(8)])
    ax3_right.set_xticklabels([f"S{i}" for i in range(8)] + [f"S{i}" for i in range(8)], fontsize=7.8)
    ax3_right.set_xlim(-0.2, 17.7)
    ax3_right.set_ylim(-0.15, 4.75)
    ax3_right.set_xlabel("Micro-Step Index (2 ms per step) — Left: Dual-coil overlap increases torque | Right: Modulo single-coil", fontsize=8.5)

    out1 = os.path.join(OUT_DIR_1, "core_labs_1_to_3_progression_and_signals.png")
    out2 = os.path.join(OUT_DIR_2, "core_labs_1_to_3_progression_and_signals.png")
    fig.savefig(out1, dpi=180)
    shutil.copy2(out1, out2)
    plt.close(fig)
    print(f"Saved: {out1}\nCopied: {out2}")


def generate_kyleauto_diagram():
    fig = plt.figure(figsize=(18, 12.5), dpi=180)
    fig.patch.set_facecolor("#F8FAFC")

    fig.suptitle(
        "KYLEauto 4-DOF Autonomous Robotic Arm: Hardware Pinout, State Machine & Actuation Timeline",
        fontsize=15, fontweight="bold", color="#0F172A", y=0.98
    )
    fig.text(
        0.5, 0.955,
        "Comparison of labs/KYLEauto/KYLEauto.ino vs. labs/KYLEauto_root/KYLEauto.ino  •  HC-SR04 Target Lock (4–7 cm) & softMove() Velocity Profiling",
        ha="center", va="center", fontsize=10.5, color="#475569", style="italic"
    )

    gs = GridSpec(
        2, 2, figure=fig,
        height_ratios=[1.0, 1.22],
        width_ratios=[1.05, 1.05],
        hspace=0.28, wspace=0.15,
        left=0.045, right=0.97, top=0.92, bottom=0.055
    )

    # =========================================================================
    # PANEL A (Top-Left): Hardware Pinout & Bug-Fix Evolution Table
    # =========================================================================
    ax_top_left = fig.add_subplot(gs[0, 0])
    ax_top_left.set_xlim(0, 1)
    ax_top_left.set_ylim(0, 1)
    ax_top_left.axis("off")
    ax_top_left.set_title(
        "PANEL A — Hardware Pinout Remapping & Initial-State Bug Fix (KYLEauto vs. KYLEauto_root)",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    # Table header & rows
    cols = ["Subsystem / Joint", "KYLEauto", "KYLEauto_root", "Home Angle", "Range & softMove Speed"]
    col_x = [0.01, 0.27, 0.42, 0.58, 0.73]
    col_w = [0.25, 0.14, 0.15, 0.14, 0.26]

    header_rect = patches.FancyBboxPatch((0.01, 0.84), 0.98, 0.11, boxstyle="round,pad=0.005,rounding_size=0.015",
                                         facecolor="#1E293B", edgecolor="#0F172A")
    ax_top_left.add_patch(header_rect)
    for cx, cw, ctitle in zip(col_x, col_w, cols):
        ax_top_left.text(cx + cw / 2, 0.895, ctitle, ha="center", va="center", color="#FFFFFF", fontsize=8.0, fontweight="bold")

    rows = [
        ("waistS (Base Yaw)", "Pin D11", "Pin D3 (PWM)", "70°", "Scan 0–135° | Drop 170° (15ms/°)"),
        ("shoulderS (Lift)", "Pin D7", "Pin D5 (PWM)", "15°", "Home 15° <-> Lift 100° (20ms/°)"),
        ("wristS (Pitch)", "Pin D4", "Pin D6 (PWM)", "30° (vs 50°)", "Home 30° <-> Ext 140° (15ms/°)"),
        ("clawS (Gripper)", "Pin D5", "Pin D9 (PWM)", "101° (vs 90°)", "101° / 170° / 130° / 160° (10–20ms/°)"),
        ("HC-SR04 Ultrasonic", "D2 / D3", "D10 / D11", "TRIG / ECHO", "30ms timeout | Grab: 4..7 cm"),
    ]
    for r_idx, row in enumerate(rows):
        ry = 0.72 - r_idx * 0.11
        bg_c = "#FFFFFF" if r_idx % 2 == 0 else "#F1F5F9"
        r_patch = patches.Rectangle((0.01, ry), 0.98, 0.105, facecolor=bg_c, edgecolor="#CBD5E1", lw=0.8)
        ax_top_left.add_patch(r_patch)
        for c_idx, (cx, cw, val) in enumerate(zip(col_x, col_w, row)):
            fw = "bold" if c_idx in (0, 2) else "normal"
            fc = "#1D4ED8" if c_idx == 2 else "#0F172A"
            ax_top_left.text(cx + cw / 2, ry + 0.052, val, ha="center", va="center", color=fc, fontsize=7.7, fontweight=fw)

    # Critical Bug Fix Callout Box at bottom of Panel A
    draw_box(
        ax_top_left, 0.01, 0.02, 0.98, 0.24,
        "Critical State-Sync Bug Fix in KYLEauto_root/KYLEauto.ino",
        [
            "• In KYLEauto: curWr initialized to 80 and curC=90, but setup() wrote wristS.write(50) -> 30° jump on first softMove()!",
            "• In KYLEauto_root: curWr=30, curC=101 matches setup() and returnSequence() end pose (70°, 15°, 30°, 101°), eliminating transient jump."
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.6
    )

    # =========================================================================
    # PANEL B (Top-Right): Autonomous State Machine & Distance Window Logic
    # =========================================================================
    ax_top_right = fig.add_subplot(gs[0, 1])
    ax_top_right.set_xlim(0, 1)
    ax_top_right.set_ylim(0, 1)
    ax_top_right.axis("off")
    ax_top_right.set_title(
        "PANEL B — Autonomous Seek-and-Retrieve State Machine & Ultrasonic Distance Windows",
        loc="left", fontsize=11, fontweight="bold", color="#1E3A8A", pad=8
    )

    draw_box(
        ax_top_right, 0.02, 0.56, 0.44, 0.38,
        "1. Active Seek Mode (dist >= 8 cm or 0)",
        [
            "• Condition: distance > 7.6 || distance == 0",
            "• ang1 += 0.35° * seekDirection every 10 ms",
            "• Bounces at 135.0° (dir=-1) and 0.0° (dir=+1)",
            "• Sub-degree PWM: writeMicroseconds(544..2400)"
        ],
        bg="#EFF6FF", edge="#2563EB", title_bg="#1D4ED8", fontsize=7.6
    )
    ax_top_right.annotate("dist in 4..7 cm\n(Lock!)", xy=(0.54, 0.75), xytext=(0.465, 0.75),
                          ha="center", va="center", fontsize=7.8, fontweight="bold", color="#DC2626",
                          arrowprops=dict(arrowstyle="->", lw=2.0, color="#DC2626"))

    draw_box(
        ax_top_right, 0.54, 0.56, 0.44, 0.38,
        "2. Target Grab Sequence (4 <= dist <= 7 cm)",
        [
            "• Settle 100 ms -> Execute 6-step grabSequence()",
            "• S1: Claw 170° (Open) | S2: Wrist 140° (Extend)",
            "• S3: Claw 130° (Grip) | S4: Shoulder 100° (Lift)",
            "• S5: Waist 170° (Swing) | S6: Claw 160° (Drop)"
        ],
        bg="#FEF2F2", edge="#DC2626", title_bg="#B91C1C", fontsize=7.6
    )

    ax_top_right.annotate("", xy=(0.76, 0.42), xytext=(0.76, 0.55),
                          arrowprops=dict(arrowstyle="->", lw=2.0, color="#059669"))

    draw_box(
        ax_top_right, 0.54, 0.04, 0.44, 0.38,
        "3. Return Homing Sequence (returnSequence)",
        [
            "• S7: Waist -> 70° | S8: Shoulder -> 15°",
            "• S9: Wrist -> 30° | S10: Claw -> 101°",
            "• Resets ang1 = 70.0°, delay(1000 ms)",
            "• Sets distance = 99 to resume scanning"
        ],
        bg="#ECFDF5", edge="#059669", title_bg="#047857", fontsize=7.6
    )
    ax_top_right.annotate("distance = 99\n(Resume)", xy=(0.24, 0.55), xytext=(0.53, 0.23),
                          ha="center", va="center", fontsize=7.8, fontweight="bold", color="#1D4ED8",
                          arrowprops=dict(arrowstyle="->", lw=1.8, color="#1D4ED8", connectionstyle="arc3,rad=-0.2"))

    # Integer distance quantization bar in bottom-left of Panel B
    draw_box(
        ax_top_right, 0.02, 0.04, 0.44, 0.38,
        "Ultrasonic Integer Distance Zones (int cm)",
        [
            "• 0 cm (Timeout >30ms): No echo -> Active Scan",
            "• 1..3 cm (Deadband): Holds pose (no scan/grab)",
            "• 4..7 cm (Grab Window): Triggers grabSequence()",
            "• >= 8 cm (Clear Range): Continuous 35°/s Waist Scan"
        ],
        bg="#FFFBEB", edge="#D97706", title_bg="#B45309", fontsize=7.6
    )

    # =========================================================================
    # PANEL C (Bottom Full-Width): Complete 4-DOF Joint Trajectory Timeline
    # =========================================================================
    ax_bot = fig.add_subplot(gs[1, :])
    ax_bot.set_title(
        "PANEL C — Complete 4-DOF Servo Actuation Trajectory & Velocity-Profiled Timeline (KYLEauto_root.ino)",
        loc="left", fontsize=11.5, fontweight="bold", color="#1E3A8A", pad=10
    )

    # Construct piecewise-linear timeline from t = -3.0 s (Seek scan) to t = 20.53 s (End of returnSequence)
    # At t = 0.0 s, target detected at Waist = 70°
    t_pts = [
        -3.00, -1.50, 0.00, 0.10,
        0.79, 1.59,   # Step 1: Claw 101 -> 170 (0.69s) + 0.8s
        3.24, 4.04,   # Step 2: Wrist 30 -> 140 (1.65s) + 0.8s
        4.84, 5.64,   # Step 3: Claw 170 -> 130 (0.80s) + 0.8s
        7.34, 8.14,   # Step 4: Shoulder 15 -> 100 (1.70s) + 0.8s
        9.64, 10.44,  # Step 5: Waist 70 -> 170 (1.50s) + 0.8s
        10.89, 11.69, # Step 6: Claw 130 -> 160 (0.45s) + 0.8s
        13.19, 13.99, # Step 7: Waist 170 -> 70 (1.50s) + 0.8s
        15.69, 16.49, # Step 8: Shoulder 100 -> 15 (1.70s) + 0.8s
        18.14, 18.94, # Step 9: Wrist 140 -> 30 (1.65s) + 0.8s
        19.53, 20.53  # Step 10: Claw 160 -> 101 (0.59s) + 1.0s
    ]

    waist_pts = [
        35.0, 87.5, 70.0, 70.0,
        70.0, 70.0,
        70.0, 70.0,
        70.0, 70.0,
        70.0, 70.0,
        170.0, 170.0,
        170.0, 170.0,
        70.0, 70.0,
        70.0, 70.0,
        70.0, 70.0,
        70.0, 70.0
    ]
    shoulder_pts = [
        15.0, 15.0, 15.0, 15.0,
        15.0, 15.0,
        15.0, 15.0,
        15.0, 15.0,
        100.0, 100.0,
        100.0, 100.0,
        100.0, 100.0,
        100.0, 100.0,
        15.0, 15.0,
        15.0, 15.0,
        15.0, 15.0
    ]
    wrist_pts = [
        30.0, 30.0, 30.0, 30.0,
        30.0, 30.0,
        140.0, 140.0,
        140.0, 140.0,
        140.0, 140.0,
        140.0, 140.0,
        140.0, 140.0,
        140.0, 140.0,
        140.0, 140.0,
        30.0, 30.0,
        30.0, 30.0
    ]
    claw_pts = [
        101.0, 101.0, 101.0, 101.0,
        170.0, 170.0,
        170.0, 170.0,
        130.0, 130.0,
        130.0, 130.0,
        130.0, 130.0,
        160.0, 160.0,
        160.0, 160.0,
        160.0, 160.0,
        160.0, 160.0,
        101.0, 101.0
    ]

    # Phase background bands
    ax_bot.axvspan(-3.0, 0.0, color="#EFF6FF", alpha=0.75)
    ax_bot.axvspan(0.0, 11.69, color="#FEF2F2", alpha=0.65)
    ax_bot.axvspan(11.69, 20.53, color="#ECFDF5", alpha=0.75)
    ax_bot.axvline(0.0, color="#DC2626", linestyle="--", lw=1.5)
    ax_bot.axvline(11.69, color="#059669", linestyle="--", lw=1.5)

    # Plot joint trajectories
    ax_bot.plot(t_pts, waist_pts, color="#2563EB", lw=2.4, marker="o", markersize=4, label="waistS (D3) — Base Yaw [70° Home, 170° Drop]")
    ax_bot.plot(t_pts, shoulder_pts, color="#D97706", lw=2.4, marker="s", markersize=4, label="shoulderS (D5) — Lift Pitch [15° Home, 100° Lift]")
    ax_bot.plot(t_pts, wrist_pts, color="#059669", lw=2.4, marker="^", markersize=4, label="wristS (D6) — Wrist Pitch [30° Home, 140° Extend]")
    ax_bot.plot(t_pts, claw_pts, color="#DC2626", lw=2.4, marker="d", markersize=4, label="clawS (D9) — End-Effector [101° Standby, 170° Open, 130° Grip, 160° Drop]")

    # Step callout annotations (carefully positioned to avoid any overlap)
    annotations = [
        (-1.5, 112, "SEEK SCAN\n0°<->135° (35°/s)", "#1D4ED8"),
        (0.55, 178, "S1: Claw Open\n101°->170°", "#B91C1C"),
        (2.45, 148, "S2: Wrist Ext\n30°->140°", "#047857"),
        (4.55, 116, "S3: Grip\n170°->130°", "#B91C1C"),
        (6.50, 90, "S4: Shoulder Lift\n15°->100°", "#B45309"),
        (8.90, 178, "S5: Waist Swing\n70°->170°", "#1D4ED8"),
        (10.75, 152, "S6: Drop\n130°->160°", "#B91C1C"),
        (12.55, 55, "S7: Waist Return\n170°->70°", "#1D4ED8"),
        (14.85, 38, "S8: Shoulder Down\n100°->15°", "#B45309"),
        (17.30, 88, "S9: Wrist Retract\n140°->30°", "#047857"),
        (19.65, 115, "S10: Claw Reset\n160°->101°", "#B91C1C"),
    ]
    for ax_x, ax_y, txt, col in annotations:
        ax_bot.text(
            ax_x, ax_y, txt,
            ha="center", va="center", fontsize=7.6, fontweight="bold", color=col,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor=col, alpha=0.92, lw=1.0)
        )

    # Regime headers at top of plot
    ax_bot.text(-1.5, 198, "STATE 1: SEEK SCANNING", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#1E3A8A")
    ax_bot.text(5.85, 198, "STATE 2: grabSequence() — 6 Interpolated Stages (0.00 s to 11.69 s)", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#991B1B")
    ax_bot.text(16.1, 198, "STATE 3: returnSequence() — 4 Homing Stages (11.69 s to 20.53 s)", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#065F46")

    ax_bot.set_xlim(-3.0, 20.8)
    ax_bot.set_ylim(0, 212)
    ax_bot.set_yticks([0, 30, 70, 100, 130, 160, 180])
    ax_bot.set_yticklabels(["0°", "30°", "70°", "100°", "130°", "160°", "180°"], fontsize=8.5, fontweight="bold")
    ax_bot.set_ylabel("Servo Joint Angle (Degrees)", fontsize=9.5, fontweight="bold")
    ax_bot.set_xlabel("Cumulative Time from Target Acquisition (seconds) — Each softMove() ramp is followed by an 800 ms settling pause", fontsize=9.5, fontweight="bold")
    ax_bot.grid(True, linestyle=":", alpha=0.5, color="#94A3B8")
    ax_bot.legend(loc="lower center", bbox_to_anchor=(0.5, 0.01), ncol=2, fontsize=8.2, framealpha=0.95, edgecolor="#CBD5E1")

    out1 = os.path.join(OUT_DIR_1, "kyleauto_architecture_and_timeline.png")
    out2 = os.path.join(OUT_DIR_2, "kyleauto_architecture_and_timeline.png")
    fig.savefig(out1, dpi=180)
    shutil.copy2(out1, out2)
    plt.close(fig)
    print(f"Saved: {out1}\nCopied: {out2}")


if __name__ == "__main__":
    generate_core_labs_1_to_3()
    generate_kyleauto_diagram()
