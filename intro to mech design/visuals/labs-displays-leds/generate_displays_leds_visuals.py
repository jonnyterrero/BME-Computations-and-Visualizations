#!/usr/bin/env python3
"""
Generate high-resolution (180 DPI) technical diagrams for Display & LED Labs:
1. seven_segment_multiplexing_and_74hc595.png
2. pwm_led_waveforms_and_voltage_control.png
"""

import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon

# Styling constants
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.labelweight": "bold",
    "figure.facecolor": "#F8FAFC",
    "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 1.0,
})

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\labs-displays-leds"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\labs-displays-leds"

os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


def draw_seven_segment_glyph(ax, x0, y0, w, h, mask, lit_color="#EF4444", off_color="#E2E8F0", show_labels=False):
    """
    Draw a 7-segment glyph centered in box [x0, x0+w] x [y0, y0+h].
    Bit ordering matches SEGMENT_TABLE[10]:
    bit 0=A, bit 1=B, bit 2=C, bit 3=D, bit 4=E, bit 5=F, bit 6=G, bit 7=DP
    """
    t = min(w, h) * 0.14  # segment thickness
    pad = t * 0.35

    # Horizontal segments: A (top), G (mid), D (bottom)
    segs = {
        0: ("A", [x0 + t, y0 + h - t, w - 2 * t, t * 0.85]),
        1: ("B", [x0 + w - t, y0 + h / 2 + pad, t * 0.85, h / 2 - t - pad]),
        2: ("C", [x0 + w - t, y0 + t, t * 0.85, h / 2 - t - pad]),
        3: ("D", [x0 + t, y0 + t * 0.15, w - 2 * t, t * 0.85]),
        4: ("E", [x0 + t * 0.15, y0 + t, t * 0.85, h / 2 - t - pad]),
        5: ("F", [x0 + t * 0.15, y0 + h / 2 + pad, t * 0.85, h / 2 - t - pad]),
        6: ("G", [x0 + t, y0 + h / 2 - t * 0.42, w - 2 * t, t * 0.85]),
    }

    for bit, (name, (sx, sy, sw, sh)) in segs.items():
        is_on = bool((mask >> bit) & 1)
        fc = lit_color if is_on else off_color
        ec = "#991B1B" if is_on else "#CBD5E1"
        lw = 1.1 if is_on else 0.7
        patch = FancyBboxPatch(
            (sx, sy), sw, sh,
            boxstyle=f"round,pad=0.0,rounding_size={t*0.25}",
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
        )
        ax.add_patch(patch)
        if show_labels:
            cx, cy = sx + sw / 2, sy + sh / 2
            ax.text(
                cx, cy, f"{name}\n(Q{bit})",
                ha="center", va="center",
                fontsize=7.5, fontweight="bold",
                color="#FFFFFF" if is_on else "#334155",
                zorder=5
            )

    # Decimal point (bit 7)
    dp_on = bool((mask >> 7) & 1)
    dp_r = t * 0.45
    dp_x = x0 + w + dp_r * 1.3
    dp_y = y0 + t * 0.55
    dp_circle = Circle(
        (dp_x, dp_y), dp_r,
        facecolor=lit_color if dp_on else off_color,
        edgecolor="#991B1B" if dp_on else "#CBD5E1",
        linewidth=1.0, zorder=3
    )
    ax.add_patch(dp_circle)
    if show_labels:
        ax.text(
            dp_x, dp_y - dp_r * 2.3, "DP (Q7)",
            ha="center", va="top", fontsize=7.5, fontweight="bold", color="#334155"
        )


def generate_seven_segment_diagram():
    fig = plt.figure(figsize=(18, 13.2), dpi=180)
    gs = fig.add_gridspec(
        2, 2,
        height_ratios=[1.12, 0.98],
        width_ratios=[1.08, 1.0],
        hspace=0.26, wspace=0.16,
        left=0.035, right=0.975, top=0.915, bottom=0.04
    )

    fig.suptitle(
        "4-Digit 7-Segment Display Multiplexing & 74HC595 Serial-to-Parallel Shift Register Architecture",
        fontsize=15, fontweight="bold", color="#0F172A", y=0.968
    )
    fig.text(
        0.5, 0.94,
        "Labs: 4_digit_seven_segment_collection  |  incomplete_turn_and_LED  |  led_display_final_working (Arduino Uno + 74HC595 + ULN2003 Stepper)",
        ha="center", va="center", fontsize=10, color="#475569", style="italic"
    )

    # =========================================================================
    # PANEL A (Top Left): 7-Segment A-G Geometry & Lookup Table (Digits 0-9)
    # =========================================================================
    ax_tl = fig.add_subplot(gs[0, 0])
    ax_tl.set_xlim(0, 100)
    ax_tl.set_ylim(0, 100)
    ax_tl.axis("off")
    ax_tl.set_title(
        "A. 7-Segment Geometry (A–G, DP) & Bitmask Lookup Table (SEGMENT_TABLE[10])",
        loc="left", pad=10, color="#1E293B"
    )

    # Background card
    ax_tl.add_patch(FancyBboxPatch(
        (0.5, 0.5), 99, 98, boxstyle="round,pad=0.3,rounding_size=2.0",
        facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.2, zorder=0
    ))

    # Left sub-card: Large labeled 7-segment anatomy
    ax_tl.add_patch(FancyBboxPatch(
        (2.5, 29), 30, 66, boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.0, zorder=1
    ))
    ax_tl.text(
        17.5, 91.5, "Segment Layout\n(MSBFIRST: Q7..Q0)",
        ha="center", va="top", fontsize=9, fontweight="bold", color="#0F172A"
    )
    draw_seven_segment_glyph(
        ax_tl, x0=7.0, y0=38.0, w=18.5, h=44.0,
        mask=0x7F, lit_color="#EF4444", off_color="#FECACA", show_labels=True
    )
    ax_tl.text(
        17.5, 31.0,
        "Anodes: Q0(A)..Q7(DP)\nCommon Cathode: LOW=ON",
        ha="center", va="bottom", fontsize=7.5, color="#475569"
    )

    # Bottom-left mini row: Digits 0-9 visual glyph strip
    ax_tl.add_patch(FancyBboxPatch(
        (2.5, 3.0), 95.0, 23.0, boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor="#0F172A", edgecolor="#334155", linewidth=1.0, zorder=1
    ))
    ax_tl.text(
        50.0, 23.5,
        "Rendered 7-Segment Glyphs for Digits 0–9 (SEGMENT_TABLE[0..9])",
        ha="center", va="top", fontsize=8.2, fontweight="bold", color="#F8FAFC", zorder=2
    )

    segment_table = [
        (0, 0x3F, "0b00111111", 63,  "A,B,C,D,E,F"),
        (1, 0x06, "0b00000110", 6,   "B,C"),
        (2, 0x5B, "0b01011011", 91,  "A,B,D,E,G"),
        (3, 0x4F, "0b01001111", 79,  "A,B,C,D,G"),
        (4, 0x66, "0b01100110", 102, "B,C,F,G"),
        (5, 0x6D, "0b01101101", 109, "A,C,D,F,G"),
        (6, 0x7D, "0b01111101", 125, "A,C,D,E,F,G"),
        (7, 0x07, "0b00000111", 7,   "A,B,C"),
        (8, 0x7F, "0b01111111", 127, "A,B,C,D,E,F,G"),
        (9, 0x6F, "0b01101111", 111, "A,B,C,D,F,G"),
    ]

    for idx, (digit, hex_val, bin_str, dec_val, seg_str) in enumerate(segment_table):
        gx = 5.2 + idx * 9.1
        gy = 7.2
        draw_seven_segment_glyph(
            ax_tl, x0=gx, y0=gy, w=5.2, h=11.8,
            mask=hex_val, lit_color="#38BDF8", off_color="#1E293B", show_labels=False
        )
        ax_tl.text(
            gx + 2.6, 4.2, f"'{digit}' (0x{hex_val:02X})",
            ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#E2E8F0"
        )

    # Right sub-table: Lookup Table for Digits 0-9
    table_x = 34.5
    table_y_top = 93.5
    row_h = 5.65
    col_widths = [7.5, 20.0, 9.0, 8.5, 18.0]
    headers = ["Digit", "Binary (DP..A)", "Hex", "Dec", "Lit Segments"]

    # Header bar
    ax_tl.add_patch(Rectangle(
        (table_x, table_y_top - row_h), sum(col_widths), row_h,
        facecolor="#1E293B", edgecolor="#CBD5E1", linewidth=0.8, zorder=2
    ))
    cx = table_x
    for h_text, cw in zip(headers, col_widths):
        ax_tl.text(
            cx + cw / 2, table_y_top - row_h / 2, h_text,
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", zorder=3
        )
        cx += cw

    for r_idx, (digit, hex_val, bin_str, dec_val, seg_str) in enumerate(segment_table):
        ry = table_y_top - (r_idx + 2) * row_h
        bg = "#F8FAFC" if r_idx % 2 == 0 else "#FFFFFF"
        ax_tl.add_patch(Rectangle(
            (table_x, ry), sum(col_widths), row_h,
            facecolor=bg, edgecolor="#E2E8F0", linewidth=0.7, zorder=2
        ))
        vals = [str(digit), bin_str, f"0x{hex_val:02X}", str(dec_val), seg_str]
        cx = table_x
        for c_idx, (val, cw) in enumerate(zip(vals, col_widths)):
            fw = "bold" if c_idx in (0, 2) else "normal"
            col = "#0F172A" if c_idx != 2 else "#0369A1"
            ax_tl.text(
                cx + cw / 2, ry + row_h / 2, val,
                ha="center", va="center", fontsize=7.8, fontweight=fw, color=col,
                family="DejaVu Sans Mono" if c_idx in (1, 2, 3) else "DejaVu Sans",
                zorder=3
            )
            cx += cw

    # Note under table for Color Classifier glyphs
    ax_tl.text(
        66.0, 29.8,
        "Color Classifier Glyphs (LSBFIRST): 'y'=0x76, 'g'=0xF6, 'r'=0x0A, 'b'=0x3E, '-'=0x92",
        ha="center", va="center", fontsize=7.4, fontweight="bold", color="#0F766E",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#CCFBF1", edgecolor="#14B8A6", lw=0.8)
    )

    # =========================================================================
    # PANEL B (Top Right): 4-Digit Time-Division Multiplexing (TDM) Timing
    # =========================================================================
    ax_tr = fig.add_subplot(gs[0, 1])
    ax_tr.set_title(
        "B. 4-Digit Time-Division Multiplexing (TDM) & Anti-Ghosting Strobe Timing",
        loc="left", pad=10, color="#1E293B"
    )

    t_ms = np.linspace(0, 8.0, 1600)  # 8 ms window showing 2 full 4-digit scan frames (1 ms/digit)
    slot = (np.floor(t_ms / 1.0).astype(int)) % 4
    in_Slot_phase = t_ms % 1.0  # 0..1 ms within each digit slot
    blank_window = in_Slot_phase < 0.14  # First 140 us: all digits blanked (HIGH) while shifting byte

    # Active-LOW Common Cathode digit select lines: LOW (0V) = Digit Enabled, HIGH (5V) = Blanked
    d1_wave = np.where((slot == 0) & (~blank_window), 0.0, 1.0)
    d2_wave = np.where((slot == 1) & (~blank_window), 0.0, 1.0)
    d3_wave = np.where((slot == 2) & (~blank_window), 0.0, 1.0)
    d4_wave = np.where((slot == 3) & (~blank_window), 0.0, 1.0)

    # LATCH_PIN (D2): Pulses LOW during shiftOut (0.02..0.12 ms of each slot), rising edge latches Q0..Q7
    latch_wave = np.where((in_Slot_phase >= 0.02) & (in_Slot_phase <= 0.12), 0.0, 1.0)

    # CLOCK_PIN (D4): Burst of 8 pulses while LATCH is LOW
    clk_wave = np.where(
        (in_Slot_phase >= 0.03) & (in_Slot_phase <= 0.11),
        0.5 * (1.0 + np.sign(np.sin(2 * np.pi * 80.0 * in_Slot_phase))),
        0.0
    )

    traces = [
        ("CLOCK (D4 / SH_CP)", clk_wave, 5.2, "#475569", "8 Clock Pulses (MSBFIRST)"),
        ("LATCH (D2 / ST_CP)", latch_wave, 4.15, "#D97706", "Rising Edge Latches Q0..Q7"),
        ("Digit 1 (D8, 1000s)", d1_wave, 3.05, "#2563EB", "Active-LOW: digits[0] = '0' (0x3F)"),
        ("Digit 2 (D7, 100s)",  d2_wave, 2.05, "#059669", "Active-LOW: digits[1] = '6' (0x7D)"),
        ("Digit 3 (D6, 10s)",   d3_wave, 1.05, "#7C3AED", "Active-LOW: digits[2] = '2' (0x5B)"),
        ("Digit 4 (D5, 1s)",    d4_wave, 0.05, "#DC2626", "Active-LOW: digits[3] = '8' (0x7F)"),
    ]

    for label, wave, offset, color, note in traces:
        y_scaled = offset + wave * 0.68
        ax_tr.plot(t_ms, y_scaled, color=color, linewidth=1.7, zorder=3)
        if "Digit" in label:
            # Shade active LOW region
            ax_tr.fill_between(
                t_ms, offset, offset + 0.68,
                where=(wave < 0.5), color=color, alpha=0.18, zorder=2
            )
        ax_tr.text(
            0.08, offset + 0.73, f"{label}  —  {note}",
            fontsize=8.0, fontweight="bold", color=color, va="bottom", ha="left"
        )

    # Highlight anti-ghosting blanking intervals at slot transitions
    for s_t in range(8):
        ax_tr.axvspan(s_t, s_t + 0.14, color="#FEF3C7", alpha=0.75, zorder=1)
        ax_tr.axvline(s_t, color="#94A3B8", linestyle="--", linewidth=0.7, zorder=2)

    # Frame brackets at top
    ax_tr.annotate(
        "", xy=(0.0, 6.25), xytext=(4.0, 6.25),
        arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.4)
    )
    ax_tr.text(
        2.0, 6.33, "TDM Scan Frame 1: Display = '0628' mm (4 Slots, POV Refresh > 250 Hz)",
        ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#0F172A"
    )
    ax_tr.annotate(
        "", xy=(4.0, 6.25), xytext=(8.0, 6.25),
        arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.4)
    )
    ax_tr.text(
        6.0, 6.33, "TDM Scan Frame 2: Non-Blocking Loop (~10 ms ULN2003 Stepper Timer)",
        ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#0F172A"
    )

    ax_tr.text(
        4.0, -0.52,
        "Anti-Ghosting Sequence in refreshDisplay():  1) Set D8..D5 HIGH (Blank All)   "
        "2) LATCH LOW → shiftOut(MSBFIRST) → LATCH HIGH   3) Pull Active Digit LOW",
        ha="center", va="top", fontsize=8.0, fontweight="bold", color="#92400E",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF3C7", edgecolor="#F59E0B", lw=1.0)
    )

    ax_tr.set_xlim(0, 8.0)
    ax_tr.set_ylim(-0.85, 6.75)
    ax_tr.set_xlabel("Time (ms) — Continuous Non-Blocking refreshDisplay() Execution", labelpad=6)
    ax_tr.set_yticks([])
    ax_tr.grid(True, axis="x", linestyle=":", alpha=0.5)

    # =========================================================================
    # PANEL C (Bottom Span): 74HC595 Pinout & Serial Pipeline vs Direct GPIO
    # =========================================================================
    ax_bot = fig.add_subplot(gs[1, :])
    ax_bot.set_xlim(0, 100)
    ax_bot.set_ylim(0, 100)
    ax_bot.axis("off")
    ax_bot.set_title(
        "C. 74HC595 Shift-Register Pinout & Serial Bit-Shifting Pipeline vs. Direct 12-Pin GPIO Wiring",
        loc="left", pad=10, color="#1E293B"
    )

    ax_bot.add_patch(FancyBboxPatch(
        (0.3, 0.5), 99.4, 97.5, boxstyle="round,pad=0.3,rounding_size=1.8",
        facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.2, zorder=0
    ))

    # --- Left Section (x: 1.5..33.5): 74HC595 16-Pin DIP Package Diagram ---
    ax_bot.add_patch(FancyBboxPatch(
        (1.5, 4.0), 31.5, 90.0, boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.0, zorder=1
    ))
    ax_bot.text(
        17.25, 90.5, "74HC595 16-Pin DIP IC Pinout",
        ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A"
    )

    # IC body
    ic_x, ic_y, ic_w, ic_h = 11.8, 12.0, 11.0, 71.0
    ax_bot.add_patch(FancyBboxPatch(
        (ic_x, ic_y), ic_w, ic_h, boxstyle="round,pad=0.1,rounding_size=0.8",
        facecolor="#1E293B", edgecolor="#0F172A", linewidth=1.5, zorder=3
    ))
    # IC notch at top
    ax_bot.add_patch(Circle((ic_x + ic_w / 2, ic_y + ic_h), 1.4, facecolor="#F8FAFC", edgecolor="#0F172A", zorder=4))
    ax_bot.text(
        ic_x + ic_w / 2, ic_y + ic_h / 2, "74HC595\n8-Bit\nSIPO\nShift\nRegister",
        ha="center", va="center", fontsize=8.2, fontweight="bold", color="#F8FAFC", zorder=4
    )

    left_pins = [
        (1,  "Q1 (Seg B)", "#2563EB"),
        (2,  "Q2 (Seg C)", "#2563EB"),
        (3,  "Q3 (Seg D)", "#2563EB"),
        (4,  "Q4 (Seg E)", "#2563EB"),
        (5,  "Q5 (Seg F)", "#2563EB"),
        (6,  "Q6 (Seg G)", "#2563EB"),
        (7,  "Q7 (Seg DP)", "#2563EB"),
        (8,  "GND (0V)",   "#475569"),
    ]
    right_pins = [
        (16, "VCC (+5V)",          "#DC2626"),
        (15, "Q0 (Seg A)",         "#2563EB"),
        (14, "DS ← D3 (DATA)",     "#059669"),
        (13, "OE ← GND (Active)",  "#475569"),
        (12, "ST_CP ← D2 (LATCH)", "#D97706"),
        (11, "SH_CP ← D4 (CLOCK)", "#7C3AED"),
        (10, "MR ← +5V (No Rst)",  "#DC2626"),
        (9,  "Q7' (Daisy Chain)",  "#64748B"),
    ]

    for idx, (pin_num, label, col) in enumerate(left_pins):
        py = ic_y + ic_h - 6.0 - idx * 8.4
        ax_bot.add_patch(Rectangle((ic_x - 1.6, py - 1.3), 1.6, 2.6, facecolor="#CBD5E1", edgecolor="#475569", zorder=2))
        ax_bot.text(ic_x + 1.2, py, str(pin_num), ha="left", va="center", fontsize=7.2, fontweight="bold", color="#94A3B8", zorder=4)
        ax_bot.text(ic_x - 2.0, py, label, ha="right", va="center", fontsize=7.6, fontweight="bold", color=col)

    for idx, (pin_num, label, col) in enumerate(right_pins):
        py = ic_y + ic_h - 6.0 - idx * 8.4
        ax_bot.add_patch(Rectangle((ic_x + ic_w, py - 1.3), 1.6, 2.6, facecolor="#CBD5E1", edgecolor="#475569", zorder=2))
        ax_bot.text(ic_x + ic_w - 1.2, py, str(pin_num), ha="right", va="center", fontsize=7.2, fontweight="bold", color="#94A3B8", zorder=4)
        ax_bot.text(ic_x + ic_w + 2.0, py, label, ha="left", va="center", fontsize=7.6, fontweight="bold", color=col)

    ax_bot.text(
        17.25, 6.8, "Pin 13 (OE)=GND  |  Pin 10 (MR)=5V",
        ha="center", va="center", fontsize=7.5, fontweight="bold", color="#334155"
    )

    # --- Middle Section (x: 34.8..69.5): Serial-to-Parallel Pipeline ---
    ax_bot.add_patch(FancyBboxPatch(
        (34.8, 4.0), 35.2, 90.0, boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.0, zorder=1
    ))
    ax_bot.text(
        52.4, 90.5, "8-Bit Serial-In Parallel-Out (SIPO) Data Pipeline",
        ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A"
    )

    stages = [
        (74.0, "1. Arduino Uno Serial Shift Engine",
         "shiftOut(DATA=D3, CLOCK=D4, MSBFIRST, byte)\nShifts Bit 7 (DP) → Bit 0 (A) on 8 rising edges of D4",
         "#ECFDF5", "#059669"),
        (52.5, "2. 8-Bit Shift Register Stage (Internal)",
         "[Bit 7: DP | G | F | E | D | C | B | Bit 0: A]\nRipple-shifted on SH_CP (Pin 11) while Outputs Held",
         "#F5F3FF", "#7C3AED"),
        (31.0, "3. 8-Bit Storage / Latch Register (ST_CP = D2)",
         "digitalWrite(LATCH=D2, LOW → HIGH)\nCopies all 8 bits simultaneously to Q0..Q7 (No Ripple)",
         "#FFFBEB", "#D97706"),
        (9.5,  "4. Parallel Segment Bus + 4 Digit Commons",
         "Q0..Q7 → 8x 220Ω Resistors → Segments A..G, DP\nD8, D7, D6, D5 → Common Cathodes D1..D4 (1 Active LOW)",
         "#EFF6FF", "#2563EB"),
    ]

    for sy, title_s, desc_s, bg_c, bd_c in stages:
        ax_bot.add_patch(FancyBboxPatch(
            (36.8, sy), 31.2, 14.5, boxstyle="round,pad=0.2,rounding_size=1.2",
            facecolor=bg_c, edgecolor=bd_c, linewidth=1.3, zorder=2
        ))
        ax_bot.text(
            52.4, sy + 10.6, title_s,
            ha="center", va="center", fontsize=8.3, fontweight="bold", color=bd_c, zorder=3
        )
        ax_bot.text(
            52.4, sy + 4.6, desc_s,
            ha="center", va="center", fontsize=7.5, color="#1E293B", zorder=3
        )
        if sy > 15.0:
            ax_bot.annotate(
                "", xy=(52.4, sy - 0.4), xytext=(52.4, sy - 6.4),
                arrowprops=dict(arrowstyle="<-", color="#334155", lw=1.6)
            )

    # --- Right Section (x: 71.2..98.5): Direct GPIO vs 74HC595 Pin Budget ---
    ax_bot.add_patch(FancyBboxPatch(
        (71.2, 4.0), 27.3, 90.0, boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.0, zorder=1
    ))
    ax_bot.text(
        84.85, 90.5, "Arduino Uno GPIO Pin Budget",
        ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A"
    )

    # Box 1: Direct GPIO Wiring (12 Pins)
    ax_bot.add_patch(FancyBboxPatch(
        (72.8, 52.0), 24.1, 33.0, boxstyle="round,pad=0.2,rounding_size=1.2",
        facecolor="#FEF2F2", edgecolor="#DC2626", linewidth=1.2, zorder=2
    ))
    ax_bot.text(
        84.85, 81.2, "Direct GPIO Drive (No IC)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#991B1B"
    )
    ax_bot.text(
        84.85, 67.5,
        "• 8 Segment Pins (A..G, DP)\n"
        "• 4 Digit Select Pins (D1..D4)\n"
        "• Total Display Pins = 12 GPIOs\n"
        "• Stepper Needs 4 Pins (D9..D12)\n"
        "✗ 16 GPIOs Needed (Exhausts Uno\n"
        "   D2..D13; blocks Serial D0/D1)",
        ha="center", va="center", fontsize=7.6, color="#7F1D1D"
    )

    # Box 2: 74HC595 Shift Register Wiring (7 Pins)
    ax_bot.add_patch(FancyBboxPatch(
        (72.8, 8.0), 24.1, 39.5, boxstyle="round,pad=0.2,rounding_size=1.2",
        facecolor="#ECFDF5", edgecolor="#059669", linewidth=1.2, zorder=2
    ))
    ax_bot.text(
        84.85, 43.5, "74HC595 + TDM Drive (Lab Design)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#065F46"
    )
    ax_bot.text(
        84.85, 25.5,
        "• 3 Shift Reg Pins: D2, D3, D4\n"
        "  (LATCH, DATA, CLOCK)\n"
        "• 4 Digit Select Pins: D5..D8\n"
        "  (1-Digit Labs: 0 Extra Pins!)\n"
        "• Total Display Pins = 7 GPIOs\n"
        "✓ Saves 5 GPIOs (42% Reduction)\n"
        "✓ Leaves D9..D12 Free for ULN2003\n"
        "   28BYJ-48 Stepper + Serial USB",
        ha="center", va="center", fontsize=7.6, color="#064E3B"
    )

    out_path_1 = os.path.join(OUT_DIR_1, "seven_segment_multiplexing_and_74hc595.png")
    out_path_2 = os.path.join(OUT_DIR_2, "seven_segment_multiplexing_and_74hc595.png")
    fig.savefig(out_path_1, dpi=180)
    plt.close(fig)
    shutil.copy2(out_path_1, out_path_2)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


def generate_pwm_led_diagram():
    fig = plt.figure(figsize=(18, 12.8), dpi=180)
    gs = fig.add_gridspec(
        2, 2,
        height_ratios=[1.05, 1.0],
        width_ratios=[1.05, 1.0],
        hspace=0.28, wspace=0.18,
        left=0.045, right=0.97, top=0.91, bottom=0.055
    )

    fig.suptitle(
        "Arduino PWM Duty-Cycle Waveforms, Effective Voltage Scaling & Multi-Channel LED Control",
        fontsize=15, fontweight="bold", color="#0F172A", y=0.968
    )
    fig.text(
        0.5, 0.938,
        "Labs: PWM_LED_Control.ino  |  PWM_LED_Voltage_Control.ino  |  PWM_LED_Pulse.ino  |  PWM_LED_RedBlue_Pulse.ino  |  LED.ino",
        ha="center", va="center", fontsize=10, color="#475569", style="italic"
    )

    # =========================================================================
    # PANEL A (Top Left): PWM Duty-Cycle Square Waves (25%, 50%, 75%, 100%)
    # =========================================================================
    ax_tl = fig.add_subplot(gs[0, 0])
    ax_tl.set_title(
        r"A. Hardware PWM Square Waves & Effective Voltage ($V_{\mathrm{eff}} = D \cdot 5.0\mathrm{V}$)",
        loc="left", pad=10, color="#1E293B"
    )

    # 3 PWM periods normalized to T_pwm (~2.04 ms at 490 Hz on Pins D3/D9, ~1.02 ms at 976 Hz on D5/D6)
    t_cycles = np.linspace(0, 3.0, 1500)
    phase = t_cycles % 1.0

    duties = [
        (0.25, 64,  1.25, "#0284C7", "25% Duty (PWM = 64)"),
        (0.50, 128, 2.50, "#059669", "50% Duty (PWM = 128)"),
        (0.75, 191, 3.75, "#D97706", "75% Duty (PWM = 191)"),
        (0.80, 204, 4.00, "#7C3AED", "80% Duty (PWM = 204, Pulse Cap / 4.0V Threshold)"),
        (1.00, 255, 5.00, "#DC2626", "100% Duty (PWM = 255)"),
    ]

    row_spacing = 6.8
    for idx, (d_frac, pwm_int, v_eff, col, label) in enumerate(reversed(duties)):
        base_y = idx * row_spacing
        wave_v = np.where(phase < d_frac, 5.0, 0.0) if d_frac < 1.0 else np.full_like(t_cycles, 5.0)
        ax_tl.plot(t_cycles, base_y + wave_v, color=col, linewidth=1.8, zorder=3)
        ax_tl.fill_between(t_cycles, base_y, base_y + wave_v, color=col, alpha=0.14, zorder=2)

        # Effective average voltage dashed line
        ax_tl.axhline(base_y + v_eff, color=col, linestyle="--", linewidth=1.3, zorder=4)
        ax_tl.axhline(base_y, color="#CBD5E1", linestyle="-", linewidth=0.7, zorder=1)

        # Label badge
        ax_tl.text(
            0.03, base_y + 5.35,
            f"{label}   →   V_eff = {v_eff:.2f} V",
            fontsize=8.1, fontweight="bold", color=col, va="bottom", ha="left"
        )
        ax_tl.text(
            2.97, base_y + v_eff + 0.25,
            f"Avg: {v_eff:.2f}V",
            fontsize=7.5, fontweight="bold", color=col, va="bottom", ha="right",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="#FFFFFF", edgecolor=col, lw=0.7, alpha=0.9)
        )

    ax_tl.set_xlim(0, 3.0)
    ax_tl.set_ylim(-1.0, 5 * row_spacing + 1.5)
    ax_tl.set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    ax_tl.set_xticklabels(["0", "0.5 T", "1.0 T", "1.5 T", "2.0 T", "2.5 T", "3.0 T"])
    ax_tl.set_xlabel("Normalized PWM Timer Period T (D3/D9: 490 Hz, T=2.04 ms  |  D5/D6: 976 Hz, T=1.02 ms)")
    ax_tl.set_yticks([i * row_spacing for i in range(5)])
    ax_tl.set_yticklabels(["0→5V\n(100%)", "0→5V\n(80%)", "0→5V\n(75%)", "0→5V\n(50%)", "0→5V\n(25%)"])
    ax_tl.set_ylabel("Instantaneous Pin Voltage")
    ax_tl.grid(True, axis="x", linestyle=":", alpha=0.5)

    # =========================================================================
    # PANEL B (Top Right): Voltage Threshold Control (PWM_LED_Voltage_Control.ino)
    # =========================================================================
    ax_tr = fig.add_subplot(gs[0, 1])
    ax_tr.set_title(
        "B. Potentiometer ADC-to-PWM Characteristic & 4.0V Threshold (PWM_LED_Voltage_Control.ino)",
        loc="left", pad=10, color="#1E293B"
    )

    adc_vals = np.linspace(0, 1023, 1024)
    v_in = adc_vals * (5.0 / 1023.0)

    # Yellow LED (Pin D9): continuous linear dimmer map(potValue, 0, 1023, 0, 255)
    yellow_pwm = (adc_vals * 255.0 / 1023.0)
    # Green LED (Pin D6): 255 when potValue < 819 (< 4.0V), 0 when >= 819
    green_pwm = np.where(adc_vals < 819, 255.0, 0.0)
    # Red (D3) & Blue (D5) envelope: 0 when < 819, alternating 0<->255 every 250 ms when >= 819
    rb_alarm_env = np.where(adc_vals >= 819, 255.0, 0.0)

    # Shade operating regions
    ax_tr.axvspan(0.0, 4.003, color="#ECFDF5", alpha=0.65, zorder=1, label="Normal Region (< 4.0V, ADC < 819)")
    ax_tr.axvspan(4.003, 5.0, color="#FEF2F2", alpha=0.75, zorder=1, label="Alarm Flash Region (≥ 4.0V, ADC ≥ 819)")
    ax_tr.axvline(4.003, color="#DC2626", linestyle="--", linewidth=1.8, zorder=4)

    ax_tr.plot(v_in, yellow_pwm, color="#EAB308", linewidth=2.6, label="Yellow LED (D9): Proportional PWM (0..255)", zorder=4)
    ax_tr.plot(v_in, green_pwm, color="#16A34A", linewidth=2.4, linestyle="-", label="Green LED (D6): Steady ON (255) below 4.0V", zorder=5)
    ax_tr.plot(v_in, rb_alarm_env, color="#DC2626", linewidth=2.2, linestyle="-.", label="Red (D3) & Blue (D5): 250 ms Strobe Active ≥ 4.0V", zorder=5)

    # Annotations
    ax_tr.annotate(
        "VOLTAGE_THRESHOLD = 819\n(V_in = 4.00 V, Yellow PWM = 204)",
        xy=(4.003, 204), xytext=(2.15, 195),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.4),
        fontsize=8.2, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF2F2", edgecolor="#DC2626", lw=1.0),
        zorder=6
    )
    ax_tr.text(
        1.8, 105,
        "Mode 1: V_in < 4.0V (ADC 0..818)\n• Green (D6) = 255 (5.0V ON)\n• Yellow (D9) = map(pot, 0..1023, 0..255)\n• Red (D3) = 0, Blue (D5) = 0",
        fontsize=8.0, color="#065F46", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor="#16A34A", lw=0.9),
        zorder=6
    )
    ax_tr.text(
        4.5, 92,
        "Mode 2: V_in ≥ 4.0V\n(ADC 819..1023)\n• Green (D6) = 0\n• Red/Blue Alternate\n  255 ↔ 0 @ 250 ms",
        ha="center", fontsize=7.8, color="#991B1B", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor="#DC2626", lw=0.9),
        zorder=6
    )

    ax_tr.set_xlim(0, 5.0)
    ax_tr.set_ylim(-12, 275)
    ax_tr.set_xlabel("Potentiometer Wiper Voltage V_in at Pin A0 (V)   [ADC = 0 .. 1023]")
    ax_tr.set_ylabel("8-Bit PWM Output Value (0 .. 255)")

    # Secondary right axis in Effective Volts
    ax_tr_r = ax_tr.twinx()
    ax_tr_r.set_ylim(-12 * 5.0 / 255.0, 275 * 5.0 / 255.0)
    ax_tr_r.set_ylabel("Effective Output Voltage V_eff (V)", color="#334155")
    ax_tr.grid(True, linestyle=":", alpha=0.55)
    ax_tr.legend(loc="lower left", fontsize=7.8, framealpha=0.95)

    # =========================================================================
    # PANEL C (Bottom Left): Triangular Breathing Ramp (PWM_LED_Pulse & RedBlue)
    # =========================================================================
    ax_bl = fig.add_subplot(gs[1, 0])
    ax_bl.set_title(
        "C. Triangular Breathing Ramp (PWM_LED_Pulse.ino & PWM_LED_RedBlue_Pulse.ino)",
        loc="left", pad=10, color="#1E293B"
    )

    # Simulate exact integer step loop from PWM_LED_Pulse.ino:
    # brightness starts at 0, fadeAmount = 5, reverses when brightness <= 0 or brightness >= 204
    def simulate_breathing(dt_ms, total_time_s):
        n_steps = int(total_time_s * 1000.0 / dt_ms) + 1
        t_arr = np.arange(n_steps) * (dt_ms / 1000.0)
        b_arr = np.zeros(n_steps)
        b = 0
        fade = 5
        for i in range(n_steps):
            b_arr[i] = b
            b += fade
            if b <= 0 or b >= 204:
                fade = -fade
        return t_arr, b_arr

    t_fixed, b_fixed = simulate_breathing(dt_ms=30.0, total_time_s=6.0)
    t_fast, b_fast = simulate_breathing(dt_ms=10.0, total_time_s=6.0)
    t_slow, b_slow = simulate_breathing(dt_ms=65.0, total_time_s=6.0)

    ax_bl.plot(
        t_fast, b_fast, color="#94A3B8", linewidth=1.2, linestyle=":",
        label="Fast Pot Setting (pulseDelay = 10 ms, T_cycle = 0.82 s)", zorder=2
    )
    ax_bl.plot(
        t_fixed, b_fixed, color="#7C3AED", linewidth=2.4,
        label="PWM_LED_Pulse.ino Fixed (pulseDelay = 30 ms, T_cycle = 2.46 s)", zorder=4
    )
    ax_bl.plot(
        t_slow, b_slow, color="#0284C7", linewidth=1.8, linestyle="--",
        label="Slow Pot Setting (pulseDelay = 65 ms, T_cycle = 5.33 s)", zorder=3
    )

    # Cap line at MAX_PWM_VALUE = 204 (4.0V)
    ax_bl.axhline(204, color="#DC2626", linestyle="--", linewidth=1.4, zorder=5)
    ax_bl.axhline(255, color="#64748B", linestyle=":", linewidth=1.0, zorder=2)

    ax_bl.text(
        0.12, 210,
        "MAX_PWM_VALUE = 204 (4.00 V / 80% Duty Cap) — Steps by fadeAmount = ±5 (Apex hits 205 ≥ 204 → reverses)",
        fontsize=8.0, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEF2F2", edgecolor="#DC2626", lw=0.8),
        zorder=6
    )
    ax_bl.text(
        0.12, 243,
        "5.00 V Rail (PWM = 255) — Unreached headroom protects LEDs & matches 4.0V design limit",
        fontsize=7.6, color="#475569", style="italic"
    )

    ax_bl.set_xlim(0, 6.0)
    ax_bl.set_ylim(-10, 270)
    ax_bl.set_xlabel("Time (seconds) — pulseDelay = map(analogRead(A0), 0, 1023, 5, 100) ms in RedBlue_Pulse")
    ax_bl.set_ylabel("PWM Brightness Value (0 .. 205)")
    ax_bl.grid(True, linestyle=":", alpha=0.55)
    ax_bl.legend(loc="lower right", fontsize=7.8, framealpha=0.95)

    # =========================================================================
    # PANEL D (Bottom Right): Out-of-Phase Red/Blue Dual-Channel Strobe & Crossfade
    # =========================================================================
    ax_br = fig.add_subplot(gs[1, 1])
    ax_br.set_title(
        "D. Dual-Channel Red (D3) & Blue (D5) Out-of-Phase Strobe & Crossfade Dynamics",
        loc="left", pad=10, color="#1E293B"
    )

    t_sec = np.linspace(0, 2.0, 2000)

    # Top track inside Panel D: 250 ms Non-Blocking Out-of-Phase Alarm Strobe (V_in >= 4.0V)
    # Toggle flips every 0.25 s (500 ms full period = 2.0 Hz)
    half_cycle = (np.floor(t_sec / 0.25).astype(int)) % 2
    red_strobe = np.where(half_cycle == 0, 5.0, 0.0)
    blue_strobe = np.where(half_cycle == 1, 5.0, 0.0)

    # Plot Red & Blue out-of-phase square envelopes (offset vertically for clarity)
    ax_br.plot(t_sec, 6.5 + red_strobe * 0.75, color="#DC2626", linewidth=2.1, label="Red LED (Pin D3): Active when redBlueToggle == true (250 ms)")
    ax_br.fill_between(t_sec, 6.5, 6.5 + red_strobe * 0.75, color="#DC2626", alpha=0.18)

    ax_br.plot(t_sec, 2.0 + blue_strobe * 0.75, color="#2563EB", linewidth=2.1, label="Blue LED (Pin D5): Active when redBlueToggle == false (250 ms)")
    ax_br.fill_between(t_sec, 2.0, 2.0 + blue_strobe * 0.75, color="#2563EB", alpha=0.18)

    # Also overlay Complementary Triangular Crossfade Waveforms (0..4.0V out-of-phase)
    tri_phase = (t_sec / 1.0) % 1.0
    tri_red = 4.0 * (1.0 - np.abs(2.0 * tri_phase - 1.0))
    tri_blue = 4.0 - tri_red
    ax_br.plot(t_sec, 6.5 + tri_red * 0.75, color="#991B1B", linewidth=1.5, linestyle="--", label="Red Triangular Ramp Envelope (0 ↔ 4.0V, PWM 0 ↔ 204)")
    ax_br.plot(t_sec, 2.0 + tri_blue * 0.75, color="#1D4ED8", linewidth=1.5, linestyle="--", label="Blue Complementary Crossfade Envelope (180° Out-of-Phase)")

    # Mark 250 ms FLASH_INTERVAL transitions
    for k in range(1, 8):
        tx = k * 0.25
        ax_br.axvline(tx, color="#94A3B8", linestyle=":", linewidth=0.9)
        if k <= 4:
            phase_name = "RED ON\n(255, 0)" if (k % 2 == 1) else "BLUE ON\n(0, 255)"
            phase_col = "#DC2626" if (k % 2 == 1) else "#2563EB"
            ax_br.text(
                tx - 0.125, 10.65, phase_name,
                ha="center", va="center", fontsize=7.6, fontweight="bold", color=phase_col
            )

    ax_br.annotate(
        "", xy=(0.0, 10.1), xytext=(0.25, 10.1),
        arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.3)
    )
    ax_br.text(0.125, 9.65, "250 ms", ha="center", va="top", fontsize=7.8, fontweight="bold", color="#0F172A")

    ax_br.set_xlim(0, 2.0)
    ax_br.set_ylim(0.2, 11.6)
    ax_br.set_xlabel("Time (seconds) — Non-Blocking millis() - lastFlashTime >= 250 ms")
    ax_br.set_yticks([2.0, 5.75, 6.5, 10.25])
    ax_br.set_yticklabels(["Blue 0V", "Blue 5V", "Red 0V", "Red 5V"])
    ax_br.set_ylabel("Channel Output State (D3 Red / D5 Blue)")
    ax_br.grid(True, axis="x", linestyle=":", alpha=0.5)
    ax_br.legend(loc="lower right", fontsize=7.5, ncol=2, framealpha=0.95)

    out_path_1 = os.path.join(OUT_DIR_1, "pwm_led_waveforms_and_voltage_control.png")
    out_path_2 = os.path.join(OUT_DIR_2, "pwm_led_waveforms_and_voltage_control.png")
    fig.savefig(out_path_1, dpi=180)
    plt.close(fig)
    shutil.copy2(out_path_1, out_path_2)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


if __name__ == "__main__":
    generate_seven_segment_diagram()
    generate_pwm_led_diagram()
