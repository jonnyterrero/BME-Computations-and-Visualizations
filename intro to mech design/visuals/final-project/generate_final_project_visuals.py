import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Set global matplotlib styles for a crisp, modern dark/clean engineering aesthetic
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 1.1,
    "figure.facecolor": "#0F172A",
    "axes.facecolor": "#1E293B",
    "text.color": "#F8FAFC",
    "axes.labelcolor": "#E2E8F0",
    "xtick.color": "#CBD5E1",
    "ytick.color": "#CBD5E1",
})

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\final-project"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\final-project"

os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


def draw_box(ax, x, y, w, h, title, body, bg_color, border_color, title_color="#FFFFFF", body_color="#E2E8F0", title_fs=9.2, body_fs=7.8):
    """Helper to draw a clean engineering node card with header bar and body."""
    card = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor=bg_color, edgecolor=border_color, lw=1.6, zorder=3
    )
    ax.add_patch(card)
    hdr_h = h * 0.34
    hdr = patches.FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor=border_color, edgecolor=border_color, lw=1.0, zorder=4
    )
    ax.add_patch(hdr)
    ax.text(
        x + w / 2.0, y + h - hdr_h / 2.0, title,
        ha="center", va="center", fontsize=title_fs, fontweight="bold", color=title_color, zorder=5
    )
    ax.text(
        x + w / 2.0, y + (h - hdr_h) / 2.0, body,
        ha="center", va="center", fontsize=body_fs, color=body_color, zorder=5, linespacing=1.25
    )


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#94A3B8", rad=0.0, label_offset=(0, 0), fs=7.6):
    """Helper to draw directed transition arrows with optional pill label."""
    conn_style = f"arc3,rad={rad}"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.35", color=color, lw=1.7, connectionstyle=conn_style),
        zorder=2
    )
    if label:
        mx = (x1 + x2) / 2.0 + label_offset[0]
        my = (y1 + y2) / 2.0 + label_offset[1]
        ax.text(
            mx, my, label,
            ha="center", va="center", fontsize=fs, fontweight="bold", color="#F8FAFC",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#0F172A", edgecolor=color, lw=1.0, alpha=0.95),
            zorder=6
        )


# ==============================================================================
# 1. FINAL PROJECT FSM ARCHITECTURE DIAGRAM
# ==============================================================================
def generate_fsm_architecture():
    fig = plt.figure(figsize=(18, 12.5), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.35, 1.0], hspace=0.22, left=0.03, right=0.97, top=0.91, bottom=0.04)

    fig.suptitle(
        "Final Project — Integrated Ball-Sorting Robotic Arm FSM & Control Flow Architecture",
        fontsize=16.5, fontweight="bold", color="#F8FAFC", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Scope: ball_sort_integrated.ino  |  final_project_final_code.ino (EEPROM 0xB011C0DE)  |  arm_v4_color_sort.ino  |  arm_v5_holder.ino",
        ha="center", va="center", fontsize=10.5, color="#94A3B8", style="italic"
    )

    # -------------------------------------------------------------------------
    # TOP PANEL: 3-Phase Integrated FSM & Fixed-Station v4/v5 Control Flow
    # -------------------------------------------------------------------------
    ax_fsm = fig.add_subplot(gs[0])
    ax_fsm.set_facecolor("#0F172A")
    ax_fsm.set_xlim(0, 100)
    ax_fsm.set_ylim(0, 100)
    ax_fsm.axis("off")

    ax_fsm.text(
        0.5, 97.5,
        "A. State Machine Topology: Interactive Calibration → Phase 1 Audit → Phase 2 Feasibility → Phase 3 Swap-Repair Dance",
        fontsize=12, fontweight="bold", color="#38BDF8", va="center"
    )

    # Row 1: Boot, Idle, Calibration & Target Setup
    draw_box(
        ax_fsm, 1.5, 68, 16.5, 22,
        "1. BOOT & EEPROM INIT",
        "• Check Magic 0xB011C0DE\n• Load saved[5][3] + 7 Poses\n• Safe Home: (90°,90°,90°)\n• Hand OPEN (35° / 170°)",
        "#1E293B", "#3B82F6"
    )

    draw_box(
        ax_fsm, 23.5, 68, 17.5, 22,
        "2. SERIAL_IDLE (9600 Bd)",
        "• Listen UART RX (D0/D1)\n• 't': Calibrate RGB Colors\n• 'a': Jog/Teach 7 Stations\n• 's': Set Target (e.g. BRYG)\n• 'r': Run Full Sort Cycle",
        "#1E293B", "#0EA5E9"
    )

    draw_box(
        ax_fsm, 46.5, 68, 23.0, 22,
        "3. TEACH & CALIBRATE ('t' / 'a' / 's')",
        "• Color Cal: Y, G, R, B, None (A3 ADC)\n• Arm Jog: e/E, f/F, w/W, g/G (±5°)\n• Save 7 Stations to EEPROM.put(0)\n• Target Parse: 4 chars in {Y,G,R,B}",
        "#1E293B", "#8B5CF6"
    )

    draw_box(
        ax_fsm, 75.0, 68, 23.5, 22,
        "4. PHASE 1: HOLDER AUDIT (i=0..3)",
        "• Verify Presence A0,A1,A2,A4 > 500\n• Pick holderPose[i] → Place sensorPose\n• Strobe G(D8), R(D7), B(D12) @ 300ms\n• 3x Euclidean Match + 7-Seg ('y','g','r','b')\n• Restore Ball to holderPose[i]",
        "#1E293B", "#F59E0B"
    )

    # Row 2: Feasibility, Dispenser Search, Swap Dance, Fixed-Station v4/v5 Mode
    draw_box(
        ax_fsm, 75.0, 34, 23.5, 22,
        "5. PHASE 2: FEASIBILITY CHECK",
        "• Dispenser Inventory D = 4 (1 of each)\n• total[c] = 1 + count(holderColor == c)\n• need[c]  = count(targetColor == c)\n• Verify ∀c: total[c] ≥ need[c]",
        "#1E293B", "#10B981"
    )

    draw_box(
        ax_fsm, 46.5, 34, 23.0, 22,
        "6. PHASE 3A: DISPENSER SEARCH",
        "• For Spot i where holder[i] != target[i]\n• Pick dispenserPickupPose (D: 4→3)\n• Place on sensorPose & Scan (3 matches)\n• Wrong Color? Return to Dispenser (D: 3→4)\n• Max 20 Attempts (Abort on exhaustion)",
        "#1E293B", "#EC4899"
    )

    draw_box(
        ax_fsm, 18.0, 34, 23.0, 22,
        "7. PHASE 3B: 4-STEP SWAP DANCE",
        "1. Target Ball rests on Sensor Pad (D=3)\n2. Pick wrong ball from holderPose[i]\n3. Return wrong ball to Dispenser (D: 3→4)\n4. Pick target from Sensor → holderPose[i]\n• Update holderColor[i] = targetColor[i]",
        "#1E293B", "#EF4444"
    )

    draw_box(
        ax_fsm, 1.5, 3, 44.0, 22,
        "8. FIXED-STATION AUTONOMOUS FSM (arm_v4_color_sort.ino / arm_v5_holder.ino)",
        "• STATE_GO_DISPENSER (20°,45°,98°) → Grab (115°) → Lift Carry (170°,170°) → STATE_GO_SENSOR (70°,45°,98°)\n"
        "• Release & Claw Backoff (70°,55°,88°) → 3D Euclidean Scan (d² ≤ 8000) → Re-Grab (115°) → Lift Carry\n"
        "• Route by Color: Y→110°, G→130°, R→150°, B→170° (or Duplicate → REJECT Bin @ 0°,60°,80°)\n"
        "• Confirm Seating via Digital Switch (D2,D3,A0,A1 LOW) or Copper Mesh (A0,A1,A2,A4 < 300) → Loop until 4/4 Filled",
        "#172554", "#38BDF8"
    )

    draw_box(
        ax_fsm, 50.0, 3, 48.5, 22,
        "9. SAFETY ABORT & COMPLETION GUARDS",
        "• ABORT Triggers: Empty Spot during Audit (ADC ≤ 500) | Unstable Sensor Read (COLOR_NONE=4) | Infeasible Target | >20 Pulls\n"
        "• Best-Effort Recovery: If COLOR_NONE occurs during Audit, arm immediately returns ball from sensorPose to holderPose[i]\n"
        "• Ultrasonic Guard (v1/v3): HC-SR04 (TRIG D2 / ECHO D3-D4) triggers STOP_HAND if obstacle < 8.0 cm; streak filter 3..6 steps\n"
        "• CYCLE COMPLETE: All 4 holder spots match user target sequence → Return to Home Pose (90°,90°,90°,OPEN) & SERIAL_IDLE",
        "#1E293B", "#22C55E"
    )

    # Arrows connecting states
    draw_arrow(ax_fsm, 18.0, 79, 23.5, 79, "Setup Done", "#3B82F6", label_offset=(0, 3.8))
    draw_arrow(ax_fsm, 41.0, 82, 46.5, 82, "cmd 't','a','s'", "#8B5CF6", label_offset=(0, 3.8))
    draw_arrow(ax_fsm, 46.5, 74, 41.0, 74, "EEPROM Saved", "#8B5CF6", label_offset=(0, -4.0))
    draw_arrow(ax_fsm, 32.2, 90, 86.0, 90, "cmd == 'r' (Calibrated & Target Set)", "#F59E0B", rad=-0.08, label_offset=(0, 4.2))
    draw_arrow(ax_fsm, 86.7, 68, 86.7, 56, "4 Spots Audited\n(D = 4)", "#10B981", label_offset=(6.8, 0))
    draw_arrow(ax_fsm, 75.0, 45, 69.5, 45, "total[c] ≥ need[c]", "#10B981", label_offset=(0, 4.5))
    draw_arrow(ax_fsm, 46.5, 45, 41.0, 45, "scanned ==\ntarget[i]", "#EF4444", label_offset=(0, 5.0))
    draw_arrow(ax_fsm, 18.0, 45, 10.0, 68, "All 4 Spots Repaired\n(=== CYCLE COMPLETE ===)", "#22C55E", rad=-0.2, label_offset=(-2.5, -2.0))
    draw_arrow(ax_fsm, 86.7, 34, 86.7, 25, "Infeasible / Empty Spot\n(=== ABORT ===)", "#EF4444", label_offset=(7.2, 0))

    # -------------------------------------------------------------------------
    # BOTTOM PANEL: Active Hardware Pinout & Actuator Matrix per FSM State
    # -------------------------------------------------------------------------
    ax_tbl = fig.add_subplot(gs[1])
    ax_tbl.axis("off")
    ax_tbl.set_title(
        "B. Active Actuators, Sensor Thresholds & Hardware Pin Assignments per FSM Phase",
        fontsize=12, fontweight="bold", loc="left", pad=8, color="#38BDF8"
    )

    col_headers = [
        "FSM Phase / Mode",
        "Servo Actuators Active\n(Integrated: D5, D6, D9, D10)",
        "RGB Illumination & Photo ADC\n(G=D8, R=D7, B=D12, S=A3)",
        "Holder Presence Sensors\n(Spots 1..4: A0, A1, A2, A4)",
        "74HC595 + 7-Seg Display\n(LATCH=D2, DATA=D3, CLK=D4)",
        "Transition / Exit Trigger"
    ]
    col_widths = [0.16, 0.21, 0.19, 0.16, 0.14, 0.14]
    col_x = np.cumsum([0.0] + col_widths[:-1])

    rows = [
        (
            "BOOT_INIT &\nSERIAL_IDLE",
            "Elbow=90°, Forearm=90°,\nWrist=90°, Hand=35° (OPEN)",
            "All LEDs LOW (off())\nPhotoresistor A3 Idle",
            "Idle (Polled on 'p'\nor before Audit)",
            "clearDisplay()\nAll segments OFF (0x00)",
            "UART RX cmd:\n't', 'a', 's', 'r'",
            "#1E293B", "#38BDF8"
        ),
        (
            "CAL_COLORS ('t') &\nCAL_ARM ('a')",
            "Interactive Jog ±5°/step\nSaves 7x ArmPose to EEPROM",
            "Strobe G→R→B (300ms ON,\n100ms OFF), 10x5ms avg A3",
            "Unmonitored during\nbench calibration",
            "Displays live calibrated\nclass letter ('y','g','r','b')",
            "5 classes & 7 poses\nsaved (0xB011C0DE)",
            "#1E293B", "#A78BFA"
        ),
        (
            "PHASE 1:\nHOLDER AUDIT",
            "holderPose[i] ↔ sensorPose\n250ms joint step / 500ms grip",
            "Active scanStableColor()\n3 consecutive k-NN matches",
            "Active Guard:\nanalogRead > 500 (Seated)",
            "Latches 'y'(0x76), 'g'(0xBE),\n'r'(0x0A), 'b'(0x3E), '?'(0xCB)",
            "i == 3 complete\nOR Abort on ADC≤500",
            "#1E293B", "#FBBF24"
        ),
        (
            "PHASE 3:\nSWAP-REPAIR DANCE",
            "DispenserPick ↔ Sensor ↔\nHolder[i] ↔ DispenserRet",
            "Scans each Dispenser ball\non Sensor Pad (D=3)",
            "Software state updated:\nholderColor[i] = target[i]",
            "Updates 7-Seg on every\ndispenser ball scan",
            "holderColor[0..3] ==\ntargetColor[0..3]",
            "#1E293B", "#F87171"
        ),
        (
            "FIXED-STATION v4/v5\n(arm_v4 / arm_v5)",
            "Shoulder: D12(v4) / D10(v5)\nClaw: 170° Open / 115° Close",
            "R=D5/D7, G=D8, B=D6/D9\nA3 d² ≤ 8000 (v4 threshold)",
            "v4: Switch LOW (D2,D3,A0,A1)\nv5: Copper Mesh ADC < 300",
            "LATCH=D13/D2, DATA=D9/D3,\nCLK=D11/D4 (LSBFIRST)",
            "filledCount == 4\nOR emptyStreak ≥ 5",
            "#172554", "#34D399"
        ),
    ]

    y_top = 0.86
    h_hdr = 0.13
    for cx, cw, h_text in zip(col_x, col_widths, col_headers):
        rect = patches.Rectangle((cx, y_top), cw, h_hdr, facecolor="#0F172A", edgecolor="#475569", lw=1.2, transform=ax_tbl.transAxes)
        ax_tbl.add_patch(rect)
        ax_tbl.text(cx + cw / 2.0, y_top + h_hdr / 2.0, h_text, ha="center", va="center", fontsize=8.4, fontweight="bold", color="#38BDF8", transform=ax_tbl.transAxes)

    row_h = 0.165
    for idx, (c0, c1, c2, c3, c4, c5, bg_c, acc_c) in enumerate(rows):
        yr = y_top - (idx + 1) * row_h
        vals = [c0, c1, c2, c3, c4, c5]
        for c_i, (cx, cw, val) in enumerate(zip(col_x, col_widths, vals)):
            cell_bg = bg_c if c_i > 0 else "#0F172A"
            rect = patches.Rectangle((cx, yr), cw, row_h, facecolor=cell_bg, edgecolor="#334155", lw=1.0, transform=ax_tbl.transAxes)
            ax_tbl.add_patch(rect)
            fw = "bold" if c_i in (0, 5) else "normal"
            fc = acc_c if c_i in (0, 5) else "#E2E8F0"
            ax_tbl.text(cx + cw / 2.0, yr + row_h / 2.0, val, ha="center", va="center", fontsize=7.9, fontweight=fw, color=fc, transform=ax_tbl.transAxes)

    out_path_1 = os.path.join(OUT_DIR_1, "final_project_fsm_architecture.png")
    out_path_2 = os.path.join(OUT_DIR_2, "final_project_fsm_architecture.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


# ==============================================================================
# 2. FINAL PROJECT SERVO TRAJECTORIES DIAGRAM
# ==============================================================================
def generate_servo_trajectories():
    fig = plt.figure(figsize=(18, 12.5), dpi=180)
    gs = GridSpec(2, 1, height_ratios=[1.45, 1.0], hspace=0.28, left=0.05, right=0.96, top=0.91, bottom=0.05)

    fig.suptitle(
        "Final Project — Multi-Channel 4-DOF Servo Joint Trajectories & Station Waypoint Schedule",
        fontsize=16.5, fontweight="bold", color="#F8FAFC", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "Exact Waypoints Across Pick → Carry → Color Sense (Backoff) → Re-Grab → Sort/Drop Cycle (arm_v4 / arm_v5 & Integrated Swap-Repair)",
        ha="center", va="center", fontsize=10.5, color="#94A3B8", style="italic"
    )

    # 13 discrete cycle steps (0..12) representing the complete Pick-Sense-Sort-Drop sequence
    steps = np.arange(13)
    step_labels = [
        "S0: Boot\nSafe Mid\n(1000ms)",
        "S1: Home\nIdle Park\n(150ms)",
        "S2: Carry\nTransit\n(Lift)",
        "S3: Disp.\nApproach\n(Open)",
        "S4: Disp.\nGrab Ball\n(300ms)",
        "S5: Lift\nto Carry\n(Transit)",
        "S6: Sensor\nPlace\n(Release)",
        "S7: Sensor\nBackoff\n(Scan 1.35s)",
        "S8: Sensor\nRe-Grab\n(300ms)",
        "S9: Lift\nto Carry\n(Sort)",
        "S10: Holder\nDrop Pose\n(500ms)",
        "S11: Lift\nConfirm\n(Mesh<300)",
        "S12: Return\nHome/Next\n(Idle)"
    ]

    # Exact angle waypoints from DIAGRAMS.md Section 5A
    # Base (Shoulder / Elbow): D12 (v4) / D10 (v5) / D5 (Integrated)
    base_yellow = np.array([90, 0, 20, 20, 20, 70, 70, 70, 70, 110, 110, 110, 0], dtype=float)
    base_green  = np.array([90, 0, 20, 20, 20, 70, 70, 70, 70, 130, 130, 130, 0], dtype=float)
    base_red    = np.array([90, 0, 20, 20, 20, 70, 70, 70, 70, 150, 150, 150, 0], dtype=float)
    base_blue   = np.array([90, 0, 20, 20, 20, 70, 70, 70, 70, 170, 170, 170, 0], dtype=float)
    base_reject = np.array([90, 0, 20, 20, 20, 70, 70, 70, 70,   0,   0,   0, 0], dtype=float)

    # Shoulder / Lift (Forearm / UpperArm): D10 (v4) / D6 (v5 & Integrated)
    lift_angles = np.array([90, 80, 170, 45, 45, 170, 45, 55, 45, 170, 45, 170, 80], dtype=float)

    # Elbow / Reach (Wrist / Forearm): D7 (v4) / D5 (v5) / D9 (Integrated)
    reach_angles = np.array([90, 55, 170, 98, 98, 170, 98, 88, 98, 170, 98, 170, 55], dtype=float)

    # Wrist / Gripper Claw (Hand): D4 (v4) / D11 (v5) -> Open=170, Closed=115
    claw_v4_v5 = np.array([170, 170, 170, 170, 115, 115, 170, 170, 115, 115, 170, 170, 170], dtype=float)
    # Integrated Gripper (D10): Open=35, Closed=85
    claw_integ = np.array([35, 35, 35, 35, 85, 85, 35, 35, 85, 85, 35, 35, 35], dtype=float)

    # -------------------------------------------------------------------------
    # TOP PANEL: Multi-Channel Joint Angle Trajectories
    # -------------------------------------------------------------------------
    ax_traj = fig.add_subplot(gs[0])
    ax_traj.set_title(
        "A. Joint Angle Trajectories θ(k) Across Pick-Sense-Sort-Drop Cycle Steps (15 ms/deg Slew | Ramped 2°/22ms in testfinal)",
        fontsize=12, fontweight="bold", loc="left", pad=10, color="#38BDF8"
    )

    # Phase shading bands
    phase_bands = [
        (-0.3, 1.5, "#1E293B", "BOOT & HOME"),
        (1.5, 4.5, "#172554", "DISPENSER PICKUP (20°, 45°, 98°)"),
        (4.5, 8.5, "#31102F", "COLOR SENSOR PAD & BACKOFF (70°, 55°, 88°)"),
        (8.5, 11.5, "#064E3B", "HOLDER SORTING BINS (110°..170°, 45°, 98°)"),
        (11.5, 12.3, "#1E293B", "PARK"),
    ]
    for x0, x1, col, lbl in phase_bands:
        ax_traj.axvspan(x0, x1, color=col, alpha=0.45, zorder=0)
        ax_traj.text((x0 + x1) / 2.0, 188, lbl, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#CBD5E1")

    # Plot Base trajectories (fan out at S9..S11 for Y/G/R/B/Reject)
    ax_traj.plot(steps, base_blue, color="#3B82F6", lw=2.8, marker="o", ms=6, label="Base/Shoulder (D12/D10/D5) → Slot 3 Blue (170°)")
    ax_traj.plot(steps[8:], base_red[8:], color="#EF4444", lw=2.2, linestyle="--", marker="s", ms=5, label="Base → Slot 2 Red (150°)")
    ax_traj.plot(steps[8:], base_green[8:], color="#10B981", lw=2.2, linestyle="--", marker="^", ms=5, label="Base → Slot 1 Green (130°)")
    ax_traj.plot(steps[8:], base_yellow[8:], color="#FACC15", lw=2.2, linestyle="--", marker="D", ms=5, label="Base → Slot 0 Yellow (110°)")
    ax_traj.plot(steps[8:], base_reject[8:], color="#94A3B8", lw=1.8, linestyle=":", marker="x", ms=5, label="Base → Reject Bin (0°)")

    # Plot Lift, Reach, and Gripper channels
    ax_traj.plot(steps, lift_angles, color="#F97316", lw=2.6, marker="o", ms=6, label="Lift / UpperArm / Forearm (D10/D6): 45° Pick/Place, 55° Backoff, 170° Carry")
    ax_traj.plot(steps, reach_angles, color="#A855F7", lw=2.6, marker="s", ms=6, label="Reach / Forearm / Wrist (D7/D5/D9): 98° Pick/Place, 88° Backoff, 170° Carry")
    ax_traj.step(steps, claw_v4_v5, where="mid", color="#22D3EE", lw=2.4, label="Claw Gripper v4/v5 (D4/D11): 170° Open / 115° Closed")
    ax_traj.step(steps, claw_integ, where="mid", color="#F43F5E", lw=2.0, linestyle="-.", label="Hand Gripper Integrated (D10): 35° Open / 85° Closed")

    # Key annotations on trajectory plot
    ax_traj.annotate(
        "Dispenser Grab\nBase=20°, Lift=45°,\nReach=98°, Claw=115°",
        xy=(4, 45), xytext=(2.7, 12),
        fontsize=8.0, fontweight="bold", color="#FDBA74",
        arrowprops=dict(arrowstyle="->", color="#F97316", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#F97316")
    )

    ax_traj.annotate(
        "Claw Backoff for Optical Scan\nLift: 45°→55° (+10°)\nReach: 98°→88° (-10°)\nPrevents Claw Shadow on A3!",
        xy=(7, 55), xytext=(5.7, 8),
        fontsize=8.0, fontweight="bold", color="#E9D5FF",
        arrowprops=dict(arrowstyle="->", color="#A855F7", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#A855F7")
    )

    ax_traj.annotate(
        "4 Holder Sort Bins\nY=110°, G=130°,\nR=150°, B=170°",
        xy=(10, 150), xytext=(8.6, 128),
        fontsize=8.2, fontweight="bold", color="#93C5FD",
        arrowprops=dict(arrowstyle="->", color="#3B82F6", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#3B82F6")
    )

    ax_traj.set_xlim(-0.3, 12.3)
    ax_traj.set_ylim(-8, 198)
    ax_traj.set_xticks(steps)
    ax_traj.set_xticklabels(step_labels, fontsize=7.9, fontweight="bold")
    ax_traj.set_yticks([0, 20, 35, 45, 55, 70, 85, 90, 98, 110, 130, 150, 170])
    ax_traj.set_ylabel("Servo Target Angle (Degrees 0°–180°)", fontsize=10, fontweight="bold")
    ax_traj.grid(True, linestyle=":", alpha=0.35, color="#64748B")
    ax_traj.legend(loc="lower left", ncol=3, fontsize=7.8, facecolor="#0F172A", edgecolor="#475569", framealpha=0.92)
    ax_traj.spines["top"].set_visible(False)
    ax_traj.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # BOTTOM PANEL: Left = 4-Step Swap Dance Timeline | Right = Waypoint Table
    # -------------------------------------------------------------------------
    gs_bot = gs[1].subgridspec(1, 2, width_ratios=[1.15, 1.25], wspace=0.14)
    ax_swap = fig.add_subplot(gs_bot[0])
    ax_wpt  = fig.add_subplot(gs_bot[1])

    ax_swap.set_title(
        "B1. Integrated 4-Step In-Place Swap-Repair Dance & Gate/Holder Inventory (D=4)",
        fontsize=11.5, fontweight="bold", loc="left", pad=8, color="#38BDF8"
    )

    swap_steps = np.arange(8)
    swap_x_labels = [
        "T0: Audit\nSpot i",
        "T1: Pull\nDisp (D=3)",
        "T2: Scan\nWrong→Ret",
        "T3: Pull\nTarget (D=3)",
        "T4: Park on\nSensor Pad",
        "T5: Pick Old\nSpot i",
        "T6: Return\nOld (D=4)",
        "T7: Sensor\n→ Spot i"
    ]
    # Dispenser ball count (4 -> 3 -> 4 -> 3 -> 3 -> 3 -> 4 -> 4)
    disp_count = np.array([4, 3, 4, 3, 3, 3, 4, 4], dtype=float)
    # Sensor Pad occupancy (0 or 1 ball)
    sensor_occ = np.array([0, 1, 0, 1, 1, 1, 1, 0], dtype=float)
    # Holder Spot i state (1=Occupied Wrong, 0=Empty during swap, 2=Occupied Correct Target)
    holder_state = np.array([1, 1, 1, 1, 1, 0, 0, 2], dtype=float)

    ax_swap.step(swap_steps, disp_count, where="post", color="#38BDF8", lw=2.8, marker="o", ms=6, label="Dispenser Inventory Count D (Max 4 Balls)")
    ax_swap.step(swap_steps, sensor_occ, where="post", color="#F59E0B", lw=2.5, marker="s", ms=6, label="Color Sensor Pad Occupancy (1 = Target Parked)")
    ax_swap.step(swap_steps, holder_state, where="post", color="#10B981", lw=2.5, marker="^", ms=6, label="Holder Spot[i] Status (1=Wrong, 0=Empty, 2=Repaired)")

    ax_swap.annotate(
        "Target Ball Found!\nParked on Sensor Pad\nwhile Arm empties Spot i",
        xy=(4, 1.0), xytext=(2.8, 2.15),
        fontsize=8.0, fontweight="bold", color="#FDE68A",
        arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#F59E0B")
    )
    ax_swap.annotate(
        "Old Ball Returned\nto Dispenser (D: 3→4)",
        xy=(6, 4.0), xytext=(4.5, 4.35),
        fontsize=8.0, fontweight="bold", color="#7DD3FC",
        arrowprops=dict(arrowstyle="->", color="#38BDF8", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#38BDF8")
    )

    ax_swap.set_xlim(-0.2, 7.2)
    ax_swap.set_ylim(-0.4, 5.0)
    ax_swap.set_xticks(swap_steps)
    ax_swap.set_xticklabels(swap_x_labels, fontsize=7.8, fontweight="bold")
    ax_swap.set_yticks([0, 1, 2, 3, 4])
    ax_swap.set_ylabel("Ball Count / Station State", fontsize=9.5, fontweight="bold")
    ax_swap.grid(True, linestyle=":", alpha=0.35, color="#64748B")
    ax_swap.legend(loc="upper left", fontsize=7.8, facecolor="#0F172A", edgecolor="#475569")
    ax_swap.spines["top"].set_visible(False)
    ax_swap.spines["right"].set_visible(False)

    # Bottom Right: Exact Station Waypoint Reference Table
    ax_wpt.axis("off")
    ax_wpt.set_title(
        "B2. Exact Servo Waypoint & Timing Reference Table (DIAGRAMS.md Sec. 5)",
        fontsize=11.5, fontweight="bold", loc="left", pad=8, color="#38BDF8"
    )

    w_headers = ["Station / Pose", "Base (D12/D10)", "Lift (D10/D6)", "Reach (D7/D5)", "Claw (v4/v5 | Int)", "Timing / Sensor"]
    w_widths = [0.24, 0.14, 0.14, 0.14, 0.17, 0.17]
    w_x = np.cumsum([0.0] + w_widths[:-1])

    w_rows = [
        ("Startup Midpoint", "90°", "90°", "90°", "170° | 35° (Open)", "1000 ms boot settle"),
        ("Home / Idle Park", "0°", "80°", "55°", "170° | 35° (Open)", "POSE_SETTLE = 150ms"),
        ("Carry / Transit", "Maintained", "170°", "170°", "115° / 170°", "15 ms/deg slew"),
        ("Dispenser Pickup", "20° (30° v4)", "45°", "98°", "170°→115° | 85°", "GRIP_HOLD = 300ms"),
        ("Sensor Pad Place", "70°", "45° (50° v4)", "98° (95° v4)", "115°→170° | 35°", "500 ms release"),
        ("Sensor Backoff", "70°", "55° (+10°)", "88° (-10°)", "170° | 35° (Open)", "250 ms + 1.35s scan"),
        ("Holder 0 (Yellow)", "110° (180° v3)", "45° (55° v4)", "98° (95° v4)", "115°→170° | 35°", "A0 > 500 | < 300"),
        ("Holder 1 (Green)", "130° (150° v3)", "45° (55° v4)", "98° (95° v4)", "115°→170° | 35°", "A1 > 500 | < 300"),
        ("Holder 2 (Red)", "150° (120° v3)", "45° (55° v4)", "98° (95° v4)", "115°→170° | 35°", "A2 > 500 | < 300"),
        ("Holder 3 (Blue)", "170° (90° v3)", "45° (55° v4)", "98° (95° v4)", "115°→170° | 35°", "A4 > 500 | < 300"),
        ("Reject Bin (v4/v5)", "0°", "60°", "80°", "115°→170° (Open)", "Duplicate color drop"),
    ]

    y_top = 0.90
    h_hdr = 0.085
    for cx, cw, h_text in zip(w_x, w_widths, w_headers):
        rect = patches.Rectangle((cx, y_top), cw, h_hdr, facecolor="#0F172A", edgecolor="#475569", lw=1.1, transform=ax_wpt.transAxes)
        ax_wpt.add_patch(rect)
        ax_wpt.text(cx + cw / 2.0, y_top + h_hdr / 2.0, h_text, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#38BDF8", transform=ax_wpt.transAxes)

    row_h = 0.078
    for idx, r_vals in enumerate(w_rows):
        yr = y_top - (idx + 1) * row_h
        bg = "#1E293B" if idx % 2 == 0 else "#172554"
        for c_i, (cx, cw, val) in enumerate(zip(w_x, w_widths, r_vals)):
            rect = patches.Rectangle((cx, yr), cw, row_h, facecolor=bg, edgecolor="#334155", lw=0.8, transform=ax_wpt.transAxes)
            ax_wpt.add_patch(rect)
            fw = "bold" if c_i == 0 else "normal"
            fc = "#FACC15" if "Yellow" in r_vals[0] and c_i == 0 else (
                 "#34D399" if "Green" in r_vals[0] and c_i == 0 else (
                 "#F87171" if "Red" in r_vals[0] and c_i == 0 else (
                 "#60A5FA" if "Blue" in r_vals[0] and c_i == 0 else "#F8FAFC")))
            ax_wpt.text(cx + cw / 2.0, yr + row_h / 2.0, val, ha="center", va="center", fontsize=7.5, fontweight=fw, color=fc, transform=ax_wpt.transAxes)

    out_path_1 = os.path.join(OUT_DIR_1, "final_project_servo_trajectories.png")
    out_path_2 = os.path.join(OUT_DIR_2, "final_project_servo_trajectories.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


# ==============================================================================
# 3. FINAL PROJECT COLOR SENSOR PIPELINE DIAGRAM
# ==============================================================================
def generate_color_sensor_pipeline():
    fig = plt.figure(figsize=(18, 12.5), dpi=180)
    gs = GridSpec(2, 2, height_ratios=[1.1, 1.15], width_ratios=[1.15, 1.15], hspace=0.28, wspace=0.16, left=0.05, right=0.96, top=0.90, bottom=0.05)

    fig.suptitle(
        "Final Project — Optical Color Detection Subsystem, 3D Euclidean Decision Boundaries & Bin Routing",
        fontsize=16.5, fontweight="bold", color="#F8FAFC", y=0.965
    )
    fig.text(
        0.5, 0.935,
        "RGB LED Strobe + Photoresistor ADC Pipeline (Pins G=D8, R=D7, B=D12, S=A3) & TCS3200 Photodiode Filter Equivalent Architecture",
        ha="center", va="center", fontsize=10.5, color="#94A3B8", style="italic"
    )

    # -------------------------------------------------------------------------
    # PANEL A (Top-Left): RGB Strobe Timing & Photoresistor ADC / TCS3200 Pipeline
    # -------------------------------------------------------------------------
    ax_time = fig.add_subplot(gs[0, 0])
    ax_time.set_title(
        "A. Sequential RGB Illumination Strobe & ADC Averaging Cycle (getColor() = 1.35 s)",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#38BDF8"
    )

    t_ms = np.linspace(0, 1350, 2700)
    # Channel 1: Green LED (Pin D8) ON 0..300ms, ADC sampled at 300..350ms, OFF 350..450ms
    g_pulse = np.where((t_ms >= 0) & (t_ms <= 350), 1.0, 0.0)
    # Channel 2: Red LED (Pin D7) ON 450..800ms, OFF 800..900ms
    r_pulse = np.where((t_ms >= 450) & (t_ms <= 800), 1.0, 0.0)
    # Channel 3: Blue LED (Pin D12) ON 900..1250ms, OFF 1250..1350ms
    b_pulse = np.where((t_ms >= 900) & (t_ms <= 1250), 1.0, 0.0)

    ax_time.plot(t_ms, g_pulse * 0.85 + 2.2, color="#10B981", lw=2.4, label="Green Strobe (Pin D8, 300ms settle + 50ms ADC)")
    ax_time.fill_between(t_ms, 2.2, g_pulse * 0.85 + 2.2, color="#10B981", alpha=0.3)

    ax_time.plot(t_ms, r_pulse * 0.85 + 1.1, color="#EF4444", lw=2.4, label="Red Strobe (Pin D7, 300ms settle + 50ms ADC)")
    ax_time.fill_between(t_ms, 1.1, r_pulse * 0.85 + 1.1, color="#EF4444", alpha=0.3)

    ax_time.plot(t_ms, b_pulse * 0.85 + 0.0, color="#3B82F6", lw=2.4, label="Blue Strobe (Pin D12, 300ms settle + 50ms ADC)")
    ax_time.fill_between(t_ms, 0.0, b_pulse * 0.85 + 0.0, color="#3B82F6", alpha=0.3)

    # Highlight 50ms ADC 10-sample windows (300-350, 750-800, 1200-1250)
    for win_start, y_off, lbl_c in [(300, 2.2, "G_adc"), (750, 1.1, "R_adc"), (1200, 0.0, "B_adc")]:
        ax_time.axvspan(win_start, win_start + 50, ymin=(y_off + 0.2) / 3.6, ymax=(y_off + 1.05) / 3.6, color="#FACC15", alpha=0.65, zorder=4)
        ax_time.text(win_start + 25, y_off + 0.92, f"avgRead()\n10×5ms → {lbl_c}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#FDE047")

    ax_time.text(
        675, 3.35,
        "Hardware Dual-Mode Note: Photoresistor Divider (Pin A3, 10-bit ADC 0..1023) | TCS3200 Equivalent: S2/S3 Photodiode Filter Select → f_out ∝ Irradiance",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color="#E2E8F0",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#0F172A", edgecolor="#38BDF8")
    )

    ax_time.set_xlim(0, 1350)
    ax_time.set_ylim(-0.2, 3.65)
    ax_time.set_yticks([0.42, 1.52, 2.62])
    ax_time.set_yticklabels(["BLUE CH\n(Pin D12)", "RED CH\n(Pin D7)", "GREEN CH\n(Pin D8)"], fontsize=8.8, fontweight="bold")
    ax_time.set_xlabel("Strobe Sequence Time (ms) — Repeated until 3 Consecutive Matches (REQUIRED_STABLE = 3)", fontsize=9.2, fontweight="bold")
    ax_time.grid(True, linestyle=":", alpha=0.35, color="#64748B")
    ax_time.legend(loc="lower left", fontsize=7.8, facecolor="#0F172A", edgecolor="#475569")
    ax_time.spines["top"].set_visible(False)
    ax_time.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # PANEL B (Top-Right): Photoresistor ADC Response Bands per Ball Class
    # -------------------------------------------------------------------------
    ax_adc = fig.add_subplot(gs[0, 1])
    ax_adc.set_title(
        "B. Calibrated 3-Channel ADC Reflectance Signatures (saved[5][3] Centroids on Pin A3)",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#38BDF8"
    )

    classes = ["Yellow Ball\n(Class 0: 'y')", "Green Ball\n(Class 1: 'g')", "Red Ball\n(Class 2: 'r')", "Blue Ball\n(Class 3: 'b')", "No Ball / Empty\n(Class 4: '?')"]
    x_cls = np.arange(len(classes))
    width = 0.25

    # Representative calibrated ADC centroids [G_adc, R_adc, B_adc] showing distinct reflectance signatures
    g_adc_vals = [760, 740, 410, 430, 260]
    r_adc_vals = [790, 430, 770, 390, 250]
    b_adc_vals = [460, 450, 400, 730, 240]
    adc_err    = [22,  20,  22,  20,  15]

    rects_g = ax_adc.bar(x_cls - width, g_adc_vals, width, yerr=adc_err, capsize=3, color="#10B981", edgecolor="#059669", label="G_adc (D8 Green Strobe)")
    rects_r = ax_adc.bar(x_cls,         r_adc_vals, width, yerr=adc_err, capsize=3, color="#EF4444", edgecolor="#B91C1C", label="R_adc (D7 Red Strobe)")
    rects_b = ax_adc.bar(x_cls + width, b_adc_vals, width, yerr=adc_err, capsize=3, color="#3B82F6", edgecolor="#1D4ED8", label="B_adc (D12 Blue Strobe)")

    for rect_group in (rects_g, rects_r, rects_b):
        for r in rect_group:
            h = r.get_height()
            ax_adc.text(r.get_x() + r.get_width() / 2.0, h + 28, f"{int(h)}", ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#E2E8F0")

    # Annotate Heuristic vs Euclidean rule
    ax_adc.text(
        2.0, 935,
        "v1 Heuristic Rules:  strongGap = 50 ADC counts  |  yellowClose: |R - G| ≤ 120 (or ≤ 50 in incomplete.ino)\n"
        "v3..Integrated Classifier:  argmin_c ||now - saved[c]||² = (G - G_c)² + (R - R_c)² + (B - B_c)²  (v4 Gate: d² ≤ 8000)",
        ha="center", va="center", fontsize=7.9, fontweight="bold", color="#FDE68A",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#0F172A", edgecolor="#F59E0B")
    )

    ax_adc.set_xticks(x_cls)
    ax_adc.set_xticklabels(classes, fontsize=8.5, fontweight="bold")
    ax_adc.set_ylim(0, 1040)
    ax_adc.set_ylabel("10-Bit SAR ADC Reading on Pin A3 (0–1023)", fontsize=9.2, fontweight="bold")
    ax_adc.grid(axis="y", linestyle=":", alpha=0.35, color="#64748B")
    ax_adc.legend(loc="upper right", fontsize=8.0, facecolor="#0F172A", edgecolor="#475569")
    ax_adc.spines["top"].set_visible(False)
    ax_adc.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # PANEL C (Bottom-Left): 2D Projection of 3D Nearest-Neighbor Decision Boundaries
    # -------------------------------------------------------------------------
    ax_vor = fig.add_subplot(gs[1, 0])
    ax_vor.set_title(
        "C. Nearest-Neighbor Decision Boundaries in (R_adc, G_adc) Feature Space & d² ≤ 8000 Gate",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#38BDF8"
    )

    # Create a 2D mesh over (R_adc, G_adc) from 150..950 with B_adc fixed at class-expected plane
    grid_r, grid_g = np.meshgrid(np.linspace(150, 950, 250), np.linspace(150, 950, 250))
    centroids_2d = np.array([
        [790, 760],  # 0: Yellow (High R, High G)
        [430, 740],  # 1: Green  (Low R, High G)
        [770, 410],  # 2: Red    (High R, Low G)
        [390, 430],  # 3: Blue   (Low R, Low G - separated along B_adc=730 axis)
        [250, 260],  # 4: No Ball (Low R, Low G, Low B)
    ])

    dists = np.zeros((5, grid_r.shape[0], grid_r.shape[1]))
    for idx, (cr, cg) in enumerate(centroids_2d):
        dists[idx] = (grid_r - cr) ** 2 + (grid_g - cg) ** 2
    nearest_cls = np.argmin(dists, axis=0)

    from matplotlib.colors import ListedColormap
    cmap_regions = ListedColormap(["#FEF08A", "#6EE7B7", "#FCA5A5", "#93C5FD", "#64748B"])
    ax_vor.contourf(grid_r, grid_g, nearest_cls, levels=[-0.5, 0.5, 1.5, 2.5, 3.5, 4.5], cmap=cmap_regions, alpha=0.25)
    ax_vor.contour(grid_r, grid_g, nearest_cls, levels=[0.5, 1.5, 2.5, 3.5], colors="#CBD5E1", linewidths=1.4, linestyles="--")

    # Plot centroids and sqrt(8000) ~= 89.4 ADC radius circles (arm_v4_color_sort threshold)
    cls_meta = [
        (790, 760, "Yellow Centroid\n(790, 760, 460)", "#FACC15"),
        (430, 740, "Green Centroid\n(430, 740, 450)", "#10B981"),
        (770, 410, "Red Centroid\n(770, 410, 400)", "#EF4444"),
        (390, 430, "Blue Centroid\n(390, 430, B=730)", "#3B82F6"),
        (250, 260, "No Ball (Empty)\n(250, 260, 240)", "#94A3B8"),
    ]
    theta_c = np.linspace(0, 2 * np.pi, 120)
    r_gate = np.sqrt(8000.0)  # ~89.4 ADC units

    for cr, cg, lbl, col in cls_meta:
        ax_vor.plot(cr, cg, marker="o", markersize=10, color=col, markeredgecolor="#0F172A", markeredgewidth=1.5, zorder=5)
        ax_vor.plot(cr + r_gate * np.cos(theta_c), cg + r_gate * np.sin(theta_c), color=col, lw=1.6, linestyle=":", zorder=4)
        ax_vor.text(
            cr, cg - 48, lbl, ha="center", va="top", fontsize=7.8, fontweight="bold", color="#F8FAFC",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#0F172A", edgecolor=col, alpha=0.9), zorder=6
        )

    ax_vor.text(
        550, 910,
        "Dotted Circles: arm_v4_color_sort.ino Threshold Gate (d² ≤ 8000 → r ≈ 89.4 ADC counts)\n"
        "Blue vs. No-Ball Orthogonal Separation: Separated along 3rd Axis B_adc (730 vs. 240, ΔB = +490)",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color="#E2E8F0",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0F172A", edgecolor="#475569")
    )

    ax_vor.set_xlim(150, 950)
    ax_vor.set_ylim(150, 950)
    ax_vor.set_xlabel("Red Channel Reflectance R_adc (Pin A3 under Pin D7 Strobe)", fontsize=9.2, fontweight="bold")
    ax_vor.set_ylabel("Green Channel Reflectance G_adc (Pin A3 under Pin D8 Strobe)", fontsize=9.2, fontweight="bold")
    ax_vor.grid(True, linestyle=":", alpha=0.3, color="#64748B")
    ax_vor.spines["top"].set_visible(False)
    ax_vor.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # PANEL D (Bottom-Right): Sorting Bin Target Angles & 7-Segment Output Mapping
    # -------------------------------------------------------------------------
    ax_bins = fig.add_subplot(gs[1, 1])
    ax_bins.axis("off")
    ax_bins.set_title(
        "D. Classification Decision → 7-Segment Shift Register & Sorting Bin Target Angles",
        fontsize=11.5, fontweight="bold", loc="left", pad=10, color="#38BDF8"
    )

    b_headers = [
        "Detected Class\n(Enum Index)",
        "74HC595 7-Seg\n(LSBFIRST Byte)",
        "v1 Sorting FSM\n(Elbow D5)",
        "v3 Merged FSM\n(Shoulder D12)",
        "v4 / v5 Fixed-Station\n(Shoulder D12/D10)",
        "Integrated Swap-Repair\n(EEPROM + Presence)"
    ]
    b_widths = [0.16, 0.16, 0.15, 0.15, 0.18, 0.20]
    b_x = np.cumsum([0.0] + b_widths[:-1])

    b_rows = [
        (
            "COLOR_YELLOW\n(Index 0)",
            "'y' → 0b01110110\n(Hex 0x76)",
            "Bin 0:\n115°",
            "Drop Bin 0:\n180°",
            "Holder Slot 0:\n110°, 45°, 98°",
            "holderPose[target=='Y']\nSpot 1 Sensor: A0 > 500",
            "#422006", "#FACC15"
        ),
        (
            "COLOR_GREEN\n(Index 1)",
            "'g' → 0b10111110\n(Hex 0xBE)",
            "Bin 1:\n135°",
            "Drop Bin 1:\n150°",
            "Holder Slot 1:\n130°, 45°, 98°",
            "holderPose[target=='G']\nSpot 2 Sensor: A1 > 500",
            "#064E3B", "#34D399"
        ),
        (
            "COLOR_RED\n(Index 2)",
            "'r' → 0b00001010\n(Hex 0x0A)",
            "Bin 2:\n155°",
            "Drop Bin 2:\n120°",
            "Holder Slot 2:\n150°, 45°, 98°",
            "holderPose[target=='R']\nSpot 3 Sensor: A2 > 500",
            "#450A0A", "#F87171"
        ),
        (
            "COLOR_BLUE\n(Index 3)",
            "'b' → 0b00111110\n(Hex 0x3E)",
            "Bin 3:\n175°",
            "Drop Bin 3:\n90°",
            "Holder Slot 3:\n170° (175° v4)",
            "holderPose[target=='B']\nSpot 4 Sensor: A4 > 500",
            "#172554", "#60A5FA"
        ),
        (
            "COLOR_NONE /\nDuplicate",
            "'?' → 0b11001011\n(Hex 0xCB)",
            "Retry Scan /\nReturn Home",
            "STATE_RESET\n(Scan 0°..135°)",
            "Empty: Retry (<5)\nDup: Reject (0°,60°,80°)",
            "Audit: Best-effort restore\nRepair: Resync D=4 & retry",
            "#1E293B", "#CBD5E1"
        ),
    ]

    y_top = 0.86
    h_hdr = 0.12
    for cx, cw, h_text in zip(b_x, b_widths, b_headers):
        rect = patches.Rectangle((cx, y_top), cw, h_hdr, facecolor="#0F172A", edgecolor="#475569", lw=1.2, transform=ax_bins.transAxes)
        ax_bins.add_patch(rect)
        ax_bins.text(cx + cw / 2.0, y_top + h_hdr / 2.0, h_text, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#38BDF8", transform=ax_bins.transAxes)

    row_h = 0.155
    for idx, (c0, c1, c2, c3, c4, c5, bg_c, acc_c) in enumerate(b_rows):
        yr = y_top - (idx + 1) * row_h
        vals = [c0, c1, c2, c3, c4, c5]
        for c_i, (cx, cw, val) in enumerate(zip(b_x, b_widths, vals)):
            cell_bg = bg_c if c_i == 0 else "#1E293B"
            rect = patches.Rectangle((cx, yr), cw, row_h, facecolor=cell_bg, edgecolor="#334155", lw=1.0, transform=ax_bins.transAxes)
            ax_bins.add_patch(rect)
            fw = "bold" if c_i in (0, 1, 4) else "normal"
            fc = acc_c if c_i in (0, 1, 4) else "#E2E8F0"
            ax_bins.text(cx + cw / 2.0, yr + row_h / 2.0, val, ha="center", va="center", fontsize=7.6, fontweight=fw, color=fc, transform=ax_bins.transAxes)

    ax_bins.text(
        0.5, 0.03,
        "Stability Filter: scanStableColor() requires REQUIRED_STABLE = 3 consecutive identical nearest-neighbor classifications before actuating servos.",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color="#38BDF8",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#0F172A", edgecolor="#38BDF8"),
        transform=ax_bins.transAxes
    )

    out_path_1 = os.path.join(OUT_DIR_1, "final_project_color_sensor_pipeline.png")
    out_path_2 = os.path.join(OUT_DIR_2, "final_project_color_sensor_pipeline.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


if __name__ == "__main__":
    generate_fsm_architecture()
    generate_servo_trajectories()
    generate_color_sensor_pipeline()
