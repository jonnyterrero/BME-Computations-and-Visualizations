#!/usr/bin/env python3
"""Generate BME 3507C FT_Biosignals_1 visualizations (09 and 09b).

Faithfully reproduces and extends the MATLAB analysis in ``FT_Biosignals_1.mlx``
and ``Jonny_FT_Biosignals_1_Report.docx`` using the two-channel EEG export
``sophia1eyesclosed_Export_alpha_beta.txt`` (fs = 200 Hz, N = 1000, T = 5.0 s,
frequency resolution df = 0.2 Hz):

- ``09_alpha_beta_biosignals.png``: 2x2 composite of the Alpha and Beta EEG
  time-domain waveforms (highlighting the 0-0.175 s start-of-record edge
  transient vs. zero-centered steady-state rhythms) and normalized single-sided
  magnitude spectra ``|FFT|/N`` over 0-50 Hz (highlighting the 8-13 Hz alpha
  band, 13-30 Hz beta band, 0 Hz DC leakage from the onset step, >30 Hz
  roll-off, and Parseval energy checks including the alpha ``x``-vs-``X``
  factor-of-1000 script typo).
- ``09b_ft_biosignals_band_analysis.png``: 2x2 diagnostic companion covering
  zoomed steady-state waveforms (slow smooth alpha vs. fast dense beta),
  raw vs. transient-trimmed (``t >= 0.175 s``) spectra confirming 0 Hz / sinc
  leakage collapse, Parseval's theorem verification across raw / script-output /
  corrected / post-transient cases, and spectral band energy distribution (%).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
CANDIDATE_BIOSIGNAL_PATHS = (
    HERE / "data" / "sophia1eyesclosed_Export_alpha_beta.txt",
    Path("/tmp/bme-src/sophia1eyesclosed_Export_alpha_beta.txt"),
)


def default_biosignal_path() -> Path | None:
    for candidate in CANDIDATE_BIOSIGNAL_PATHS:
        if candidate.exists():
            return candidate
    return None

plt.rcParams.update(
    {
        "font.size": 11,
        "axes.titlesize": 12,
        "axes.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.35,
        "grid.linestyle": "-",
        "axes.axisbelow": True,
        "savefig.dpi": 170,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
    }
)

C_TIME = "#1d4e89"
C_MAG = "#0f4c5c"
C_PHASE = "#9a3412"
C_SECOND = "#b45309"
C_THIRD = "#3f6212"
C_MUTED = "#94a3b8"


def save(fig: plt.Figure, name: str) -> Path:
    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / name
    fig.savefig(path)
    plt.close(fig)
    return path


def one_sided_band_energies(spec: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """Return one-sided frequencies and Parseval energy per bin (sum == E_freq)."""
    n = spec.size
    df = fs / n
    f1 = np.arange(n // 2 + 1) * df
    e1 = np.zeros(n // 2 + 1, dtype=float)
    e1[0] = (np.abs(spec[0]) ** 2) * df / (fs**2)
    if n % 2 == 0:
        e1[1 : n // 2] = 2.0 * (np.abs(spec[1 : n // 2]) ** 2) * df / (fs**2)
        e1[n // 2] = (np.abs(spec[n // 2]) ** 2) * df / (fs**2)
    else:
        e1[1 : n // 2 + 1] = 2.0 * (np.abs(spec[1 : n // 2 + 1]) ** 2) * df / (fs**2)
    return f1, e1


def band_fractions(spec: np.ndarray, fs: float) -> dict[str, tuple[float, float]]:
    """Compute (energy, percentage) in standard EEG analysis bands."""
    f1, e1 = one_sided_band_energies(spec, fs)
    total = float(np.sum(e1))
    masks = {
        "low_lt4Hz": (f1 >= 0.0) & (f1 < 4.0),
        "theta_4_8Hz": (f1 >= 4.0) & (f1 < 8.0),
        "alpha_8_13Hz": (f1 >= 8.0) & (f1 <= 13.0),
        "beta_13_30Hz": (f1 > 13.0) & (f1 <= 30.0),
        "high_gt30Hz": f1 > 30.0,
    }
    return {
        key: (float(np.sum(e1[mask])), 100.0 * float(np.sum(e1[mask])) / total)
        for key, mask in masks.items()
    }


def peak_in(freqs: np.ndarray, mag: np.ndarray, lo: float, hi: float) -> tuple[float, float]:
    band = (freqs >= lo) & (freqs <= hi)
    idx = np.where(band)[0][int(np.argmax(mag[band]))]
    return float(freqs[idx]), float(mag[idx])


def biosignals(path: Path) -> dict:
    """Generate 09_alpha_beta_biosignals.png and 09b_ft_biosignals_band_analysis.png."""
    data = np.loadtxt(path, skiprows=1)
    alpha, beta = data[:, 0], data[:, 1]
    fs = 200.0
    N = int(alpha.size)
    dt = 1.0 / fs
    df = fs / N
    t = np.arange(N) * dt
    f = np.arange(N) * df
    half = slice(0, N // 2 + 1)

    # Full-record FFT and Parseval energies (matching FT_Biosignals_1.mlx)
    X = np.fft.fft(alpha)
    Y = np.fft.fft(beta)
    a_mag = np.abs(X) / N
    b_mag = np.abs(Y) / N

    a_et = float(np.sum(np.abs(alpha) ** 2) * dt)
    a_ef = float(np.sum(np.abs(X) ** 2) * df / (fs**2))
    # Typo on line 24 of FT_Biosignals_1.mlx: uses lowercase x instead of uppercase X
    a_ef_bug = float(np.sum(np.abs(alpha) ** 2) * df / (fs**2))

    b_et = float(np.sum(np.abs(beta) ** 2) * dt)
    b_ef = float(np.sum(np.abs(Y) ** 2) * df / (fs**2))

    # Start-of-record transient: 26 clamped samples (0-0.125 s), settling by t = 0.175 s (idx 35)
    transient_idx = 35
    t_trans = float(t[transient_idx])
    alpha_ss = alpha[transient_idx:]
    beta_ss = beta[transient_idx:]
    Nc = int(alpha_ss.size)
    dfc = fs / Nc
    fc = np.arange(Nc) * dfc
    half_c = slice(0, Nc // 2 + 1)

    Xc = np.fft.fft(alpha_ss)
    Yc = np.fft.fft(beta_ss)
    a_ss_mag = np.abs(Xc) / Nc
    b_ss_mag = np.abs(Yc) / Nc
    a_ss_et = float(np.sum(np.abs(alpha_ss) ** 2) * dt)
    a_ss_ef = float(np.sum(np.abs(Xc) ** 2) * dfc / (fs**2))
    b_ss_et = float(np.sum(np.abs(beta_ss) ** 2) * dt)
    b_ss_ef = float(np.sum(np.abs(Yc) ** 2) * dfc / (fs**2))

    # Key spectral landmarks
    a_dc = float(a_mag[0])
    b_dc = float(b_mag[0])
    b_low_f, b_low_pk = peak_in(f[half], b_mag[half], 0.0, 4.0)
    a_band_f, a_band_pk = peak_in(f[half], a_mag[half], 8.0, 13.0)
    a_sec_f, a_sec_pk = peak_in(f[half], a_mag[half], 9.0, 9.8)
    b_band_f, b_band_pk = peak_in(f[half], b_mag[half], 13.0, 30.0)
    b_sec_f, b_sec_pk = peak_in(f[half], b_mag[half], 16.0, 22.0)

    a_clean_f, a_clean_pk = peak_in(fc[half_c], a_ss_mag[half_c], 8.0, 13.0)
    b_clean_f, b_clean_pk = peak_in(fc[half_c], b_ss_mag[half_c], 13.0, 30.0)

    a_bands_raw = band_fractions(X, fs)
    b_bands_raw = band_fractions(Y, fs)
    a_bands_clean = band_fractions(Xc, fs)
    b_bands_clean = band_fractions(Yc, fs)

    # -------------------------------------------------------------------------
    # Figure 09: Core 2x2 Time & Frequency Analysis (FT_Biosignals_1.mlx + Report)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 7.9))
    ax_at, ax_af = axes[0, 0], axes[0, 1]
    ax_bt, ax_bf = axes[1, 0], axes[1, 1]

    # Top-left: Alpha time domain (scaled x10^3 to match MATLAB's x10^-3 / report mV)
    ax_at.axvspan(0.0, t_trans, color=C_SECOND, alpha=0.13, label="Onset transient (0–0.175 s)")
    ax_at.plot(t, alpha * 1e3, color=C_TIME, lw=0.95)
    ax_at.set_xlim(0.0, 5.0)
    ax_at.set_ylim(-5.2, 22.8)
    ax_at.set_xlabel("t (s)")
    ax_at.set_ylabel(r"amplitude ($\times 10^{-3}\;\mathrm{V}$, or mV)")
    ax_at.set_title("Alpha-band EEG, time domain (slow, smooth ~10 Hz)")
    ax_at.annotate(
        f"Edge transient plateau\n+{alpha[0]*1e3:.2f} (0–0.125 s, 26 pts)",
        xy=(0.08, alpha[0] * 1e3),
        xytext=(0.55, 16.4),
        fontsize=8.7,
        color=C_SECOND,
        arrowprops={"arrowstyle": "->", "color": C_SECOND, "lw": 0.9},
    )
    ax_at.text(
        2.52,
        10.0,
        f"Steady-state (t ≥ {t_trans:.3f} s):\n"
        f"[{alpha_ss.min()*1e3:.2f}, +{alpha_ss.max()*1e3:.2f}] × 10⁻³\n"
        f"RMS = {np.sqrt(np.mean(alpha_ss**2))*1e3:.2f} × 10⁻³",
        fontsize=8.5,
        color=C_TIME,
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # Top-right: Alpha magnitude spectrum |X(f)| / N (0-50 Hz, scaled x10^4)
    ax_af.axvspan(8.0, 13.0, color=C_TIME, alpha=0.13, label="Alpha band (8–13 Hz)")
    ax_af.plot(f[half], a_mag[half] * 1e4, color=C_MAG, lw=1.1)
    ax_af.axvline(a_band_f, color=C_SECOND, lw=0.95, ls="--")
    ax_af.scatter([0.0, a_band_f], [a_dc * 1e4, a_band_pk * 1e4], color=[C_PHASE, C_SECOND], s=24, zorder=4)
    ax_af.set_xlim(0.0, 50.0)
    ax_af.set_ylim(0.0, 7.0)
    ax_af.set_xlabel("f (Hz)   [script xlabel typo: 'Time']")
    ax_af.set_ylabel(r"$|X(f)| / N \;\; (\times 10^{-4})$")
    ax_af.set_title("Alpha magnitude spectrum (0–50 Hz)")
    ax_af.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.4)
    ax_af.annotate(
        f"0 Hz DC = {a_dc*1e4:.2f}×10⁻⁴\n(from t ≈ 0 transient)",
        xy=(0.2, a_dc * 1e4),
        xytext=(5.2, 5.55),
        fontsize=8.5,
        color=C_PHASE,
        arrowprops={"arrowstyle": "->", "color": C_PHASE, "lw": 0.9},
    )
    ax_af.annotate(
        f"8–13 Hz alpha peak:\n{a_band_f:.1f} Hz ({a_band_pk*1e4:.2f}×10⁻⁴)\n"
        f"2nd peak: {a_sec_f:.1f} Hz ({a_sec_pk*1e4:.2f}×10⁻⁴)",
        xy=(a_band_f, a_band_pk * 1e4),
        xytext=(15.5, 3.25),
        fontsize=8.5,
        color=C_SECOND,
        arrowprops={"arrowstyle": "->", "color": C_SECOND, "lw": 0.9},
    )
    ax_af.text(
        22.0,
        0.95,
        f"Sinc ripples (15–50 Hz) from 0.13 s step;\n"
        f">30 Hz holds {a_bands_raw['high_gt30Hz'][1]:.1f}% of raw energy\n"
        f"E_time = {a_et:.4e} | E_freq = {a_ef:.4e}\n"
        f"(script x-typo printed {a_ef_bug:.4e})",
        fontsize=8.2,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # Bottom-left: Beta time domain (scaled x10^3)
    ax_bt.axvspan(0.0, t_trans, color=C_PHASE, alpha=0.12, label="Onset transient (0–0.175 s)")
    ax_bt.plot(t, beta * 1e3, color=C_SECOND, lw=0.85)
    ax_bt.set_xlim(0.0, 5.0)
    ax_bt.set_ylim(-13.2, 5.6)
    ax_bt.set_xlabel("t (s)")
    ax_bt.set_ylabel(r"amplitude ($\times 10^{-3}\;\mathrm{V}$, or mV)")
    ax_bt.set_title("Beta-band EEG, time domain (fast, dense 13–25 Hz)")
    ax_bt.annotate(
        f"Edge transient plateau\n{beta[0]*1e3:.2f} (0–0.125 s, 26 pts)",
        xy=(0.08, beta[0] * 1e3),
        xytext=(0.52, -11.8),
        fontsize=8.7,
        color=C_PHASE,
        arrowprops={"arrowstyle": "->", "color": C_PHASE, "lw": 0.9},
    )
    ax_bt.text(
        2.55,
        -12.1,
        f"Steady-state (t ≥ {t_trans:.3f} s):\n"
        f"[{beta_ss.min()*1e3:.2f}, +{beta_ss.max()*1e3:.2f}] × 10⁻³\n"
        f"RMS = {np.sqrt(np.mean(beta_ss**2))*1e3:.2f} × 10⁻³",
        fontsize=8.5,
        color="#7c2d12",
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # Bottom-right: Beta magnitude spectrum |Y(f)| / N (0-50 Hz, scaled x10^4)
    ax_bf.axvspan(13.0, 30.0, color=C_PHASE, alpha=0.12, label="Beta band (13–30 Hz)")
    ax_bf.plot(f[half], b_mag[half] * 1e4, color=C_PHASE, lw=1.05)
    ax_bf.axvline(b_band_f, color=C_MAG, lw=0.95, ls="--")
    ax_bf.scatter(
        [b_low_f, b_band_f, b_sec_f],
        [b_low_pk * 1e4, b_band_pk * 1e4, b_sec_pk * 1e4],
        color=[C_SECOND, C_MAG, C_MAG],
        s=24,
        zorder=4,
    )
    ax_bf.set_xlim(0.0, 50.0)
    ax_bf.set_ylim(0.0, 3.65)
    ax_bf.set_xlabel("f (Hz)")
    ax_bf.set_ylabel(r"$|Y(f)| / N \;\; (\times 10^{-4})$")
    ax_bf.set_title("Beta magnitude spectrum (0–50 Hz)")
    ax_bf.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.4)
    ax_bf.annotate(
        f"DC = {b_dc*1e4:.2f}×10⁻⁴\n(0.4 Hz lobe: {b_low_pk*1e4:.2f}×10⁻⁴)",
        xy=(b_low_f, b_low_pk * 1e4),
        xytext=(4.6, 2.98),
        fontsize=8.5,
        color=C_SECOND,
        arrowprops={"arrowstyle": "->", "color": C_SECOND, "lw": 0.9},
    )
    ax_bf.annotate(
        f"13–30 Hz beta cluster (13–25 Hz):\n"
        f"peaks {b_band_f:.1f} Hz ({b_band_pk*1e4:.2f}×10⁻⁴) & {b_sec_f:.1f} Hz ({b_sec_pk*1e4:.2f}×10⁻⁴)",
        xy=(b_band_f, b_band_pk * 1e4),
        xytext=(15.2, 2.32),
        fontsize=8.4,
        color=C_MAG,
        arrowprops={"arrowstyle": "->", "color": C_MAG, "lw": 0.9},
    )
    ax_bf.text(
        31.2,
        0.92,
        f"Roll-off >30–40 Hz\n"
        f"(>30 Hz: {b_bands_raw['high_gt30Hz'][1]:.1f}% energy)\n"
        f"Parseval exact match:\n"
        f"E_time = E_freq = {b_et:.4e}",
        fontsize=8.2,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    fig.suptitle(
        f"FT_Biosignals_1 — Alpha (8–13 Hz) & Beta (13–30 Hz) EEG Analysis   "
        f"(fs = {fs:.0f} Hz, N = {N}, T = {N*dt:.1f} s, Δf = {df:.1f} Hz)",
        fontsize=12.5,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    save(fig, "09_alpha_beta_biosignals.png")

    # -------------------------------------------------------------------------
    # Figure 09b: Steady-State Zoom, Transient Detrending, Parseval & Band Power
    # -------------------------------------------------------------------------
    fig2, axes2 = plt.subplots(2, 2, figsize=(12.0, 8.1))
    ax_zoom, ax_det = axes2[0, 0], axes2[0, 1]
    ax_pars, ax_band = axes2[1, 0], axes2[1, 1]

    # (0, 0) Zoomed steady-state comparison (1.0 to 2.5 s)
    zmask = (t >= 1.0) & (t <= 2.5)
    ax_zoom.plot(
        t[zmask],
        beta[zmask] * 1e3,
        color=C_SECOND,
        lw=1.05,
        alpha=0.88,
        label="Beta (fast, dense ~13–25 Hz)",
    )
    ax_zoom.plot(
        t[zmask],
        alpha[zmask] * 1e3,
        color=C_TIME,
        lw=1.65,
        label="Alpha (slow, smooth ~10.4 Hz)",
    )
    ax_zoom.set_xlim(1.0, 2.5)
    ax_zoom.set_ylim(-6.3, 5.8)
    ax_zoom.set_xlabel("t (s)   [post-transient 1.5 s window]")
    ax_zoom.set_ylabel(r"amplitude ($\times 10^{-3}\;\mathrm{V}$, or mV)")
    ax_zoom.set_title("Steady-state waveform comparison (1.0–2.5 s)")
    ax_zoom.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.6)
    ax_zoom.text(
        1.03,
        -5.85,
        "Without the t < 0.175 s edge step, both signals center on 0:\n"
        "• Alpha: ~15 smooth cycles in 1.5 s (~10 Hz)\n"
        "• Beta: ~24–30 rapid cycles in 1.5 s (~16–20 Hz)",
        fontsize=8.3,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.28", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # (0, 1) Raw vs. Post-transient (t >= 0.175 s) spectra over 0-40 Hz
    ax_det.axvspan(8.0, 13.0, color=C_TIME, alpha=0.10)
    ax_det.axvspan(13.0, 30.0, color=C_PHASE, alpha=0.09)
    ax_det.plot(
        f[half],
        a_mag[half] * 1e4,
        color=C_TIME,
        lw=0.9,
        ls="--",
        alpha=0.48,
        label="Alpha raw (N=1000)",
    )
    ax_det.plot(
        fc[half_c],
        a_ss_mag[half_c] * 1e4,
        color=C_TIME,
        lw=1.45,
        label=f"Alpha clean (t≥0.175 s, pk {a_clean_f:.1f} Hz)",
    )
    ax_det.plot(
        f[half],
        b_mag[half] * 1e4,
        color=C_PHASE,
        lw=0.9,
        ls="--",
        alpha=0.48,
        label="Beta raw (N=1000)",
    )
    ax_det.plot(
        fc[half_c],
        b_ss_mag[half_c] * 1e4,
        color=C_PHASE,
        lw=1.35,
        label=f"Beta clean (t≥0.175 s, pk {b_clean_f:.1f} Hz)",
    )
    ax_det.set_xlim(0.0, 40.0)
    ax_det.set_ylim(0.0, 6.85)
    ax_det.set_xlabel("f (Hz)")
    ax_det.set_ylabel(r"$|\mathrm{FFT}| / N \;\; (\times 10^{-4})$")
    ax_det.set_title("Cleaner extraction test: raw vs. transient-trimmed (t ≥ 0.175 s)")
    ax_det.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.0)
    ax_det.annotate(
        f"Alpha 0 Hz drops 9.0×\n({a_dc*1e4:.2f} → {a_ss_mag[0]*1e4:.2f}×10⁻⁴)\n& sinc ripples vanish",
        xy=(0.35, a_ss_mag[0] * 1e4),
        xytext=(7.2, 3.15),
        fontsize=8.2,
        color=C_TIME,
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
        arrowprops={"arrowstyle": "->", "color": C_TIME, "lw": 0.9},
    )
    ax_det.text(10.5, 6.3, "8–13 Hz", ha="center", fontsize=8.2, color=C_TIME, weight="bold")
    ax_det.text(16.8, 6.3, "13–30 Hz", ha="center", fontsize=8.2, color=C_PHASE, weight="bold")

    # (1, 0) Parseval's Theorem Verification & x-vs-X factor-of-1000 bug
    groups = ["Alpha\n(raw N=1000)", "Beta\n(raw N=1000)", "Alpha\n(t≥0.175 s)", "Beta\n(t≥0.175 s)"]
    x_pos = np.arange(len(groups))
    width = 0.25

    e_time_vals = [a_et, b_et, a_ss_et, b_ss_et]
    e_script_vals = [a_ef_bug, b_ef, a_ss_ef, b_ss_ef]
    e_corr_vals = [a_ef, b_ef, a_ss_ef, b_ss_ef]

    ax_pars.bar(x_pos - width, e_time_vals, width, color=C_TIME, label=r"$E_{\mathrm{time}} = \sum |x|^2 \Delta t$")
    ax_pars.bar(
        x_pos,
        e_script_vals,
        width,
        color=C_SECOND,
        label=r"$E_{\mathrm{freq}}$ (script output)",
    )
    ax_pars.bar(
        x_pos + width,
        e_corr_vals,
        width,
        color=C_MAG,
        label=r"$E_{\mathrm{freq}} = \sum |X|^2 \Delta f / f_s^2$",
    )
    ax_pars.set_yscale("log")
    ax_pars.set_ylim(1e-9, 5e-3)
    ax_pars.set_xticks(x_pos)
    ax_pars.set_xticklabels(groups, fontsize=9.2)
    ax_pars.set_ylabel("Energy (V²·s; labeled mV²·s in report)")
    ax_pars.set_title("Parseval's theorem check & Alpha x-vs-X typo (÷N = ÷1000)")
    ax_pars.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.0)

    # Value callouts on Parseval bars
    ax_pars.annotate(
        "Script output: 5.51e−8\n(Σ|x|² typo → ÷1000 = ÷N)",
        xy=(0.0, a_ef_bug),
        xytext=(0.72, 3.0e-4),
        ha="center",
        fontsize=8.2,
        color=C_PHASE,
        weight="bold",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#cbd5e1", "alpha": 0.94},
        arrowprops={
            "arrowstyle": "->",
            "color": C_PHASE,
            "lw": 1.0,
            "connectionstyle": "arc3,rad=0.18",
        },
    )
    for idx, val in enumerate(e_time_vals):
        ax_pars.text(
            idx,
            val * 1.42,
            f"{val:.2e}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            color="#1e293b",
        )

    # (1, 1) Spectral band energy breakdown (%): Raw vs Post-transient
    band_keys = ["low_lt4Hz", "theta_4_8Hz", "alpha_8_13Hz", "beta_13_30Hz", "high_gt30Hz"]
    band_labels = ["<4 Hz\n(DC/step)", "4–8 Hz\n(Theta)", "8–13 Hz\n(Alpha)", "13–30 Hz\n(Beta)", ">30 Hz\n(High-f)"]
    xb = np.arange(len(band_keys))
    bw = 0.19

    a_raw_pct = [a_bands_raw[k][1] for k in band_keys]
    a_cln_pct = [a_bands_clean[k][1] for k in band_keys]
    b_raw_pct = [b_bands_raw[k][1] for k in band_keys]
    b_cln_pct = [b_bands_clean[k][1] for k in band_keys]

    ax_band.bar(xb - 1.5 * bw, a_raw_pct, bw, color="#93c5fd", edgecolor=C_TIME, lw=0.7, label="Alpha raw")
    bars_ac = ax_band.bar(xb - 0.5 * bw, a_cln_pct, bw, color=C_TIME, label="Alpha clean (t≥0.175 s)")
    ax_band.bar(xb + 0.5 * bw, b_raw_pct, bw, color="#fdba74", edgecolor=C_PHASE, lw=0.7, label="Beta raw")
    bars_bc = ax_band.bar(xb + 1.5 * bw, b_cln_pct, bw, color=C_PHASE, label="Beta clean (t≥0.175 s)")

    ax_band.set_xticks(xb)
    ax_band.set_xticklabels(band_labels, fontsize=9.2)
    ax_band.set_ylim(0.0, 108.0)
    ax_band.set_ylabel("Share of total signal energy (%)")
    ax_band.set_title("Band energy share: onset step (<4 Hz) vs. physiological bands")
    ax_band.legend(
        loc="upper center",
        ncol=2,
        frameon=True,
        facecolor="white",
        edgecolor="#cbd5e1",
        fontsize=8.1,
    )

    # Annotate key percentages cleanly
    ax_band.text(0 - 1.5 * bw, a_raw_pct[0] + 1.6, f"{a_raw_pct[0]:.1f}%", ha="center", fontsize=7.9, color=C_TIME)
    ax_band.text(0 + 0.5 * bw, b_raw_pct[0] + 1.6, f"{b_raw_pct[0]:.1f}%", ha="center", fontsize=7.9, color=C_PHASE)
    for bar, pct, col in [
        (bars_ac[1], a_cln_pct[1], C_TIME),
        (bars_ac[2], a_cln_pct[2], C_TIME),
        (bars_bc[2], b_cln_pct[2], C_PHASE),
        (bars_bc[3], b_cln_pct[3], C_PHASE),
        (bars_bc[4], b_cln_pct[4], C_PHASE),
    ]:
        ax_band.text(
            bar.get_x() + bar.get_width() / 2.0,
            pct + 1.6,
            f"{pct:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.0,
            color=col,
            weight="bold" if pct > 50 else "normal",
        )

    fig2.suptitle(
        "FT_Biosignals_1 — Steady-State Rhythms, Edge-Transient Removal & Parseval Band Breakdown",
        fontsize=12.5,
    )
    fig2.tight_layout(rect=(0, 0, 1, 0.955))
    save(fig2, "09b_ft_biosignals_band_analysis.png")

    return {
        "N": N,
        "fs": fs,
        "dt": dt,
        "df": df,
        "transient_samples_flat": 26,
        "transient_trim_s": t_trans,
        "alpha_E_time": a_et,
        "alpha_E_freq": a_ef,
        "alpha_E_freq_as_written": a_ef_bug,
        "alpha_DC_mag": a_dc,
        "alpha_band_peak_Hz": a_band_f,
        "alpha_band_peak_mag": a_band_pk,
        "alpha_clean_E": a_ss_et,
        "alpha_clean_peak_Hz": a_clean_f,
        "alpha_clean_peak_mag": a_clean_pk,
        "alpha_bands_raw_pct": {k: v[1] for k, v in a_bands_raw.items()},
        "alpha_bands_clean_pct": {k: v[1] for k, v in a_bands_clean.items()},
        "beta_E_time": b_et,
        "beta_E_freq": b_ef,
        "beta_DC_mag": b_dc,
        "beta_low_peak_Hz": b_low_f,
        "beta_low_peak_mag": b_low_pk,
        "beta_band_peak_Hz": b_band_f,
        "beta_band_peak_mag": b_band_pk,
        "beta_secondary_peak_Hz": b_sec_f,
        "beta_secondary_peak_mag": b_sec_pk,
        "beta_clean_E": b_ss_et,
        "beta_clean_peak_Hz": b_clean_f,
        "beta_clean_peak_mag": b_clean_pk,
        "beta_bands_raw_pct": {k: v[1] for k, v in b_bands_raw.items()},
        "beta_bands_clean_pct": {k: v[1] for k, v in b_bands_clean.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--biosignal",
        type=Path,
        default=default_biosignal_path(),
        help="Path to sophia1eyesclosed_Export_alpha_beta.txt",
    )
    args = parser.parse_args()
    if args.biosignal is None or not args.biosignal.exists():
        raise SystemExit(
            "Pass --biosignal /path/to/sophia1eyesclosed_Export_alpha_beta.txt"
        )
    summary = biosignals(args.biosignal)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
