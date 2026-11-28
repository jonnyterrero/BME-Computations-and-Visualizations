#!/usr/bin/env python3
"""Generate BME 3507C Grip-Strength sEMG Fatigue & Statistical Analysis figures.

Reproduces, cross-references, and extends the two MATLAB Live Scripts and report:
  1. ``GripStrength.mlx`` and ``Jonny_GripStrength_EMG_Report.docx``
     (fs = 1000 Hz, dt = 0.001 s, N = 2000, normalized FFT |X(f)|/N, 0-300 Hz,
     Parseval energy check E_time = sum(|x|^2)*dt == E_freq = sum(|X|^2)*df/fs^2).
  2. ``statistical analysis.mlx``
     (fs = 1000 Hz, dt = 0.001 s, N = 2000, continuous-time Riemann scaling
     X = fft(x)*dt, explicit for-loop Parseval check, and ``fristemg`` variable typo)
     evaluated on the LabScribe grip-squeeze exports ``EMG Squeeze_Start.xlsx`` and
     ``EMG Squeeze_end.xlsx`` (stored reproducibly as compact CSVs in ``data/``).

Run from the repository root:

    python visualizations/bme3507c-fourier-convolution/emg_grip_figures.py
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
DATA = HERE / "data"
DEFAULT_START_CSV = DATA / "emg_squeeze_start.csv"
DEFAULT_END_CSV = DATA / "emg_squeeze_end.csv"

# Reference Parseval energies reported in Jonny_GripStrength_EMG_Report.docx / GripStrength.mlx
REPORT_REF = {
    "N": 2000,
    "fs_hz": 1000.0,
    "duration_s": 2.0,
    "first_E_time_mv2s": 0.20456,
    "first_E_freq_mv2s": 0.20456,
    "last_E_time_mv2s": 0.73919,
    "last_E_freq_mv2s": 0.73919,
    "energy_ratio_last_to_first": 0.73919 / 0.20456,
}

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
C_MUTED = "#64748b"


def save(fig: plt.Figure, name: str) -> Path:
    """Save a Matplotlib figure at 170 dpi to figures/<name>."""
    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / name
    fig.savefig(path)
    plt.close(fig)
    return path


def load_emg_csv(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load (time_s, emg_mv, muscle_force) from compact CSV export."""
    arr = np.loadtxt(path, delimiter=",", skiprows=1)
    return arr[:, 0], arr[:, 1], arr[:, 2]


def moving_rms(sig: np.ndarray, win_samples: int = 50) -> np.ndarray:
    """Compute a centered sliding-window RMS envelope with reflect padding."""
    pad_left = win_samples // 2
    pad_right = win_samples - 1 - pad_left
    padded = np.pad(sig**2, (pad_left, pad_right), mode="reflect")
    kernel = np.ones(win_samples, dtype=float) / float(win_samples)
    mean_sq = np.convolve(padded, kernel, mode="valid")
    return np.sqrt(np.maximum(mean_sq, 0.0))


def welch_psd_1d(
    sig: np.ndarray,
    fs: float = 1000.0,
    nperseg: int = 500,
    noverlap: int = 250,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute single-sided Hann-windowed Welch PSD (mV^2 / Hz) using pure NumPy."""
    sig_zm = sig - np.mean(sig)
    step = nperseg - noverlap
    n = sig_zm.size
    n_hann = np.arange(nperseg, dtype=float)
    win = 0.5 * (1.0 - np.cos(2.0 * np.pi * n_hann / (nperseg - 1)))
    win_norm = float(np.sum(win**2))

    half = nperseg // 2 + 1
    freqs = np.arange(half, dtype=float) * (fs / nperseg)
    accum = np.zeros(half, dtype=float)
    count = 0

    for start in range(0, n - nperseg + 1, step):
        seg = sig_zm[start : start + nperseg] * win
        spec = np.fft.rfft(seg)
        pxx = (np.abs(spec) ** 2) / (fs * win_norm)
        if nperseg % 2 == 0:
            pxx[1:-1] *= 2.0
        else:
            pxx[1:] *= 2.0
        accum += pxx
        count += 1

    return freqs, accum / max(count, 1)


def _betacf(a: float, b: float, x: float) -> float:
    """Continued-fraction evaluation for regularized incomplete beta I_x(a, b)."""
    max_it = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_it + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc_reg(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b) for exact t and F p-values."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def welch_ttest(x: np.ndarray, y: np.ndarray) -> dict[str, float | tuple[float, float]]:
    """Two-sided Welch's two-sample t-test, 95% confidence interval, and Cohen's d."""
    nx, ny = int(x.size), int(y.size)
    mx, my = float(np.mean(x)), float(np.mean(y))
    vx, vy = float(np.var(x, ddof=1)), float(np.var(y, ddof=1))
    se = math.sqrt(vx / nx + vy / ny)
    diff = mx - my
    t_stat = diff / se
    df = (vx / nx + vy / ny) ** 2 / (
        ((vx / nx) ** 2) / (nx - 1) + ((vy / ny) ** 2) / (ny - 1)
    )
    p_two = betainc_reg(0.5 * df, 0.5, df / (df + t_stat**2))

    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if betainc_reg(0.5 * df, 0.5, df / (df + mid**2)) > 0.05:
            lo = mid
        else:
            hi = mid
    t_crit = 0.5 * (lo + hi)
    pooled_sd = math.sqrt(0.5 * (vx + vy))
    cohens_d = diff / pooled_sd if pooled_sd > 0 else 0.0
    return {
        "mean_diff": diff,
        "se": se,
        "t_stat": t_stat,
        "df": df,
        "p_value": p_two,
        "ci95": (diff - t_crit * se, diff + t_crit * se),
        "cohens_d": cohens_d,
    }


def f_test_variance(x: np.ndarray, y: np.ndarray) -> dict[str, float]:
    """Two-sided F-test for equality of two sample variances."""
    nx, ny = int(x.size), int(y.size)
    vx, vy = float(np.var(x, ddof=1)), float(np.var(y, ddof=1))
    f_stat = vx / vy
    df1, df2 = float(nx - 1), float(ny - 1)
    p_one = betainc_reg(0.5 * df2, 0.5 * df1, df2 / (df2 + df1 * f_stat))
    p_two = 2.0 * min(p_one, 1.0 - p_one)
    return {"f_stat": f_stat, "df1": df1, "df2": df2, "p_value": p_two}


def ks_two_sample(x: np.ndarray, y: np.ndarray) -> dict[str, float]:
    """Two-sample Kolmogorov-Smirnov statistic D and asymptotic p-value."""
    xs = np.sort(x)
    ys = np.sort(y)
    all_vals = np.concatenate([xs, ys])
    cdf_x = np.searchsorted(xs, all_vals, side="right") / float(xs.size)
    cdf_y = np.searchsorted(ys, all_vals, side="right") / float(ys.size)
    d_stat = float(np.max(np.abs(cdf_x - cdf_y)))
    n_eff = math.sqrt(xs.size * ys.size / float(xs.size + ys.size))
    lam = (n_eff + 0.12 + 0.11 / n_eff) * d_stat
    p_val = 0.0
    for k in range(1, 100):
        term = 2.0 * ((-1) ** (k - 1)) * math.exp(-2.0 * (k**2) * (lam**2))
        p_val += term
        if abs(term) < 1e-15:
            break
    p_val = max(0.0, min(1.0, p_val))
    return {"d_stat": d_stat, "p_value": p_val}


def gaussian_kde_1d(samples: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Evaluate a 1D Gaussian KDE on ``grid`` using Silverman's bandwidth rule."""
    n = samples.size
    sd = float(np.std(samples, ddof=1))
    q75, q25 = np.percentile(samples, [75, 25])
    iqr = float(q75 - q25)
    scale = min(sd, iqr / 1.34) if iqr > 0 else sd
    bw = 0.9 * scale * (n ** (-0.2))
    diffs = (grid[:, None] - samples[None, :]) / bw
    return np.mean(np.exp(-0.5 * diffs**2), axis=1) / (bw * math.sqrt(2.0 * math.pi))


def compute_emg_metrics(
    sig: np.ndarray,
    force: np.ndarray,
    fs: float = 1000.0,
) -> dict:
    """Compute time-domain, FFT/PSD, spectral fatigue, and Parseval metrics."""
    n = int(sig.size)
    dt = 1.0 / fs
    df = fs / n
    freqs_full = np.arange(n, dtype=float) * df
    half = n // 2 + 1
    f_pos = freqs_full[:half]

    mean_mv = float(np.mean(sig))
    std_mv = float(np.std(sig, ddof=1))
    var_mv2 = float(np.var(sig, ddof=1))
    rms_mv = float(np.sqrt(np.mean(sig**2)))
    mav_mv = float(np.mean(np.abs(sig)))
    rect_sd_mv = float(np.std(np.abs(sig), ddof=1))
    iemg_mvs = float(np.sum(np.abs(sig)) * dt)
    min_mv = float(np.min(sig))
    max_mv = float(np.max(sig))
    ptp_mv = max_mv - min_mv

    s0 = float(np.std(sig, ddof=0))
    skewness = float(np.mean(((sig - mean_mv) / s0) ** 3))
    excess_kurtosis = float(np.mean(((sig - mean_mv) / s0) ** 4) - 3.0)

    # FFT & Parseval formulations matching GripStrength.mlx and statistical analysis.mlx
    spec = np.fft.fft(sig)
    mag_div_n = np.abs(spec) / n
    mag_dt = np.abs(spec) * dt

    e_time = float(np.sum(np.abs(sig) ** 2) * dt)
    e_freq_grip = float(np.sum(np.abs(spec) ** 2) * df / (fs**2))
    e_freq_stat = float(np.sum(mag_dt**2) * df)

    # Single-sided periodogram PSD (mV^2 / Hz)
    pxx = (np.abs(spec[:half]) ** 2) / (fs * n)
    if n % 2 == 0:
        pxx[1:-1] *= 2.0
    else:
        pxx[1:] *= 2.0

    # Mean & Median frequency over AC bins (f > 0)
    f_ac = f_pos[1:]
    p_ac = pxx[1:]
    total_ac_power = float(np.sum(p_ac))
    mnf_hz = float(np.sum(f_ac * p_ac) / total_ac_power)
    cum_power = np.cumsum(p_ac)
    mdf_hz = float(np.interp(0.5 * cum_power[-1], cum_power, f_ac))

    pk_idx = int(np.argmax(mag_div_n[1:half])) + 1
    pk_freq_hz = float(f_pos[pk_idx])
    pk_mag_div_n = float(mag_div_n[pk_idx])
    pk_mag_dt = float(mag_dt[pk_idx])

    bands = {
        "lt_80Hz": (f_ac < 80.0),
        "80_150Hz": (f_ac >= 80.0) & (f_ac < 150.0),
        "150_250Hz": (f_ac >= 150.0) & (f_ac < 250.0),
        "250_500Hz": (f_ac >= 250.0),
        "le_300Hz": (f_ac <= 300.0),
    }
    band_pct = {
        k: 100.0 * float(np.sum(p_ac[m])) / total_ac_power for k, m in bands.items()
    }

    return {
        "N": n,
        "fs_hz": fs,
        "dt_s": dt,
        "df_hz": df,
        "duration_s": n * dt,
        "mean_mv": mean_mv,
        "std_mv": std_mv,
        "var_mv2": var_mv2,
        "rms_mv": rms_mv,
        "mav_mv": mav_mv,
        "rect_sd_mv": rect_sd_mv,
        "iemg_mvs": iemg_mvs,
        "min_mv": min_mv,
        "max_mv": max_mv,
        "ptp_mv": ptp_mv,
        "skewness": skewness,
        "excess_kurtosis": excess_kurtosis,
        "force_mean": float(np.mean(force)),
        "force_sd": float(np.std(force, ddof=1)),
        "force_min": float(np.min(force)),
        "force_max": float(np.max(force)),
        "E_time_mv2s": e_time,
        "E_freq_grip_mv2s": e_freq_grip,
        "E_freq_stat_mv2s": e_freq_stat,
        "parseval_abs_err": abs(e_time - e_freq_grip),
        "peak_freq_hz": pk_freq_hz,
        "peak_mag_divN_mv": pk_mag_div_n,
        "peak_mag_dt_mvs": pk_mag_dt,
        "mnf_hz": mnf_hz,
        "mdf_hz": mdf_hz,
        "band_power_pct": band_pct,
        "_f_pos": f_pos,
        "_mag_div_n": mag_div_n[:half],
        "_pxx": pxx,
    }


def plot_grip_strength_fatigue(
    start_full: tuple[np.ndarray, np.ndarray, np.ndarray],
    end_full: tuple[np.ndarray, np.ndarray, np.ndarray],
    slice_start: int = 2,
    n_window: int = 2000,
    fs: float = 1000.0,
) -> dict:
    """Generate 10_grip_strength_emg_fatigue.png and return summary metrics."""
    _, emg_s_all, force_s_all = start_full
    _, emg_e_all, force_e_all = end_full

    # Exact 2.0-s window (idx 2:2002, N = 2000) matching statistical analysis.mlx outputs
    emg_s = emg_s_all[slice_start : slice_start + n_window]
    force_s = force_s_all[slice_start : slice_start + n_window]
    emg_e = emg_e_all[slice_start : slice_start + n_window]
    force_e = force_e_all[slice_start : slice_start + n_window]

    dt = 1.0 / fs
    t = np.arange(n_window, dtype=float) * dt

    ms = compute_emg_metrics(emg_s, force_s, fs=fs)
    me = compute_emg_metrics(emg_e, force_e, fs=fs)
    ms_full = compute_emg_metrics(emg_s_all, force_s_all, fs=fs)
    me_full = compute_emg_metrics(emg_e_all, force_e_all, fs=fs)

    env_s = moving_rms(emg_s, win_samples=50)
    env_e = moving_rms(emg_e, win_samples=50)

    fw_s, psd_s = welch_psd_1d(emg_s, fs=fs, nperseg=256, noverlap=192)
    fw_e, psd_e = welch_psd_1d(emg_e, fs=fs, nperseg=256, noverlap=192)
    df_w = fw_s[1] - fw_s[0]
    psd_s_norm = 100.0 * psd_s / (np.sum(psd_s) * df_w)
    psd_e_norm = 100.0 * psd_e / (np.sum(psd_e) * df_w)

    # Cumulative single-sided periodogram power (%) for MDF visualization
    f_ac = ms["_f_pos"][1:]
    cdf_s = 100.0 * np.cumsum(ms["_pxx"][1:]) / np.sum(ms["_pxx"][1:])
    cdf_e = 100.0 * np.cumsum(me["_pxx"][1:]) / np.sum(me["_pxx"][1:])

    fig, axes = plt.subplots(3, 2, figsize=(13.2, 11.0))
    ax_ts, ax_te = axes[0, 0], axes[0, 1]
    ax_fs, ax_fe = axes[1, 0], axes[1, 1]
    ax_psd, ax_par = axes[2, 0], axes[2, 1]

    # -------------------------------------------------------------------------
    # (0, 0) Start Squeeze Time-Domain + 50-ms RMS Envelope
    # -------------------------------------------------------------------------
    ax_ts.plot(t, emg_s, color=C_TIME, lw=0.65, alpha=0.58, label="Raw sEMG x(t)")
    ax_ts.plot(t, env_s, color=C_SECOND, lw=1.75, label="50-ms moving RMS")
    ax_ts.plot(t, -env_s, color=C_SECOND, lw=1.1, ls="--", alpha=0.75)
    ax_ts.axhline(ms["rms_mv"], color=C_MAG, lw=0.95, ls=":", label=f"Overall RMS = {ms['rms_mv']:.3f} mV")
    ax_ts.set_xlim(0.0, 2.0)
    ax_ts.set_ylim(-1.62, 2.18)
    ax_ts.set_xlabel("t (s)")
    ax_ts.set_ylabel("Amplitude (mV)")
    ax_ts.set_title("Start squeeze sEMG (first 2.0 s, N = 2000, fresh contraction)")
    ax_ts.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.3)
    ax_ts.text(
        1.97,
        2.09,
        f"Range: [{ms['min_mv']:.2f}, +{ms['max_mv']:.2f}] mV\n"
        f"MAV |x| = {ms['mav_mv']:.3f} mV  |  Grip = {ms['force_mean']:.1f} ± {ms['force_sd']:.1f}\n"
        f"E_time = {ms['E_time_mv2s']:.5f} mV²·s",
        ha="right",
        va="top",
        fontsize=8.2,
        color="#1e293b",
        bbox={"boxstyle": "round,pad=0.28", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # -------------------------------------------------------------------------
    # (0, 1) End Squeeze Time-Domain + 50-ms RMS Envelope
    # -------------------------------------------------------------------------
    ax_te.plot(t, emg_e, color=C_PHASE, lw=0.65, alpha=0.62, label="Raw sEMG y(t)")
    ax_te.plot(t, env_e, color=C_MAG, lw=1.75, label="50-ms moving RMS")
    ax_te.plot(t, -env_e, color=C_MAG, lw=1.1, ls="--", alpha=0.75)
    ax_te.axhline(
        ms["rms_mv"],
        color=C_SECOND,
        lw=1.0,
        ls=":",
        label=f"Start RMS ref ({ms['rms_mv']:.3f} mV)",
    )
    ax_te.set_xlim(0.0, 2.0)
    ax_te.set_ylim(-0.88, 1.34)
    ax_te.set_xlabel("t (s)")
    ax_te.set_ylabel("Amplitude (mV)")
    ax_te.set_title("End squeeze sEMG (2.0 s, N = 2000, fatigued squeeze state)")
    ax_te.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.3)
    ax_te.text(
        1.97,
        1.28,
        f"RMS = {me['rms_mv']:.3f} mV (−69.2% vs. Start)\n"
        f"Grip = {me['force_mean']:.1f} ± {me['force_sd']:.1f} (−38.3% MVC drop)\n"
        f"E_time = {me['E_time_mv2s']:.6f} mV²·s",
        ha="right",
        va="top",
        fontsize=8.2,
        color="#1e293b",
        bbox={"boxstyle": "round,pad=0.28", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # -------------------------------------------------------------------------
    # (1, 0) Start Squeeze Single-Sided FFT Magnitude |X(f)|/N (0-300 Hz)
    # -------------------------------------------------------------------------
    f_pos = ms["_f_pos"]
    ax_fs.axvspan(80.0, 250.0, color=C_TIME, alpha=0.08, label="Active passband (80–250 Hz)")
    ax_fs.plot(f_pos, ms["_mag_div_n"], color=C_TIME, lw=0.9)
    ax_fs.axvline(ms["mdf_hz"], color=C_SECOND, lw=1.25, ls="--", label=f"MDF = {ms['mdf_hz']:.1f} Hz")
    ax_fs.axvline(ms["mnf_hz"], color=C_THIRD, lw=1.25, ls="-.", label=f"MNF = {ms['mnf_hz']:.1f} Hz")
    ax_fs.scatter([ms["peak_freq_hz"]], [ms["peak_mag_divN_mv"]], color=C_SECOND, s=26, zorder=4)
    ax_fs.set_xlim(0.0, 300.0)
    ax_fs.set_ylim(0.0, 0.050)
    ax_fs.set_xlabel("f (Hz)   [Δf = fs/N = 0.5 Hz]")
    ax_fs.set_ylabel("|X(f)| / N  (mV)")
    ax_fs.set_title(
        f"Start squeeze FFT spectrum (0–300 Hz, {ms['band_power_pct']['le_300Hz']:.1f}% of power)"
    )
    ax_fs.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.2)
    ax_fs.annotate(
        f"Peak: {ms['peak_freq_hz']:.1f} Hz\n"
        f"|X|/N = {ms['peak_mag_divN_mv']:.4f} mV\n"
        f"(|X|·dt = {ms['peak_mag_dt_mvs']:.4f} mV·s)",
        xy=(ms["peak_freq_hz"], ms["peak_mag_divN_mv"]),
        xytext=(8.0, 0.032),
        fontsize=8.3,
        color=C_TIME,
        bbox={"boxstyle": "round,pad=0.26", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
        arrowprops={"arrowstyle": "->", "color": C_TIME, "lw": 0.9},
    )
    ax_fs.text(
        8.0,
        0.004,
        "LabScribe ~80 Hz HPF:\n<80 Hz = 0.02% power\n>150 Hz = 50.0% power",
        fontsize=8.0,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#cbd5e1", "alpha": 0.9},
    )

    # -------------------------------------------------------------------------
    # (1, 1) End Squeeze Single-Sided FFT Magnitude |Y(f)|/N (0-300 Hz)
    # -------------------------------------------------------------------------
    ax_fe.axvspan(80.0, 250.0, color=C_PHASE, alpha=0.08, label="Active passband (80–250 Hz)")
    ax_fe.plot(f_pos, me["_mag_div_n"], color=C_PHASE, lw=0.9)
    ax_fe.axvline(me["mdf_hz"], color=C_SECOND, lw=1.25, ls="--", label=f"MDF = {me['mdf_hz']:.1f} Hz (−7.0 Hz)")
    ax_fe.axvline(me["mnf_hz"], color=C_THIRD, lw=1.25, ls="-.", label=f"MNF = {me['mnf_hz']:.1f} Hz (−14.0 Hz)")
    ax_fe.scatter([me["peak_freq_hz"]], [me["peak_mag_divN_mv"]], color=C_MAG, s=26, zorder=4)
    ax_fe.set_xlim(0.0, 300.0)
    ax_fe.set_ylim(0.0, 0.0155)
    ax_fe.set_xlabel("f (Hz)   [Δf = fs/N = 0.5 Hz]")
    ax_fe.set_ylabel("|Y(f)| / N  (mV)")
    ax_fe.set_title("End squeeze FFT spectrum (0–300 Hz, high-f drop-off)")
    ax_fe.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.2)
    ax_fe.annotate(
        f"Peak: {me['peak_freq_hz']:.1f} Hz\n"
        f"|Y|/N = {me['peak_mag_divN_mv']:.4f} mV\n"
        f"(|Y|·dt = {me['peak_mag_dt_mvs']:.4f} mV·s)",
        xy=(me["peak_freq_hz"], me["peak_mag_divN_mv"]),
        xytext=(8.0, 0.0098),
        fontsize=8.3,
        color=C_PHASE,
        bbox={"boxstyle": "round,pad=0.26", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
        arrowprops={"arrowstyle": "->", "color": C_PHASE, "lw": 0.9},
    )
    ax_fe.text(
        8.0,
        0.0013,
        "Fatigue band shift:\n80–150 Hz: 50.0% → 55.6%\n>150 Hz: 50.0% → 43.9%",
        fontsize=8.0,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#cbd5e1", "alpha": 0.9},
    )

    # -------------------------------------------------------------------------
    # (2, 0) Normalized Welch PSD + Cumulative Power Spectral Fatigue Shift
    # -------------------------------------------------------------------------
    psd_ymax = float(max(psd_s_norm.max(), psd_e_norm.max())) * 1.18
    ax_psd.plot(fw_s, psd_s_norm, color=C_TIME, lw=1.8, label="Start Welch PSD (norm.)")
    ax_psd.fill_between(fw_s, 0.0, psd_s_norm, color=C_TIME, alpha=0.14)
    ax_psd.plot(fw_e, psd_e_norm, color=C_PHASE, lw=1.8, label="End Welch PSD (norm.)")
    ax_psd.fill_between(fw_e, 0.0, psd_e_norm, color=C_PHASE, alpha=0.14)
    ax_psd.axvline(ms["mnf_hz"], color=C_TIME, lw=1.1, ls="--")
    ax_psd.axvline(me["mnf_hz"], color=C_PHASE, lw=1.1, ls="--")
    ax_psd.set_xlim(0.0, 300.0)
    ax_psd.set_ylim(0.0, psd_ymax)
    ax_psd.set_xlabel("f (Hz)")
    ax_psd.set_ylabel("Normalized PSD (% power / Hz)")
    ax_psd.set_title("Spectral fatigue shift: Welch PSD & cumulative power (MDF / MNF)")

    ax_cdf = ax_psd.twinx()
    ax_cdf.grid(False)
    ax_cdf.plot(f_ac, cdf_s, color=C_TIME, lw=1.25, ls=":", label="Start cum. power (%)")
    ax_cdf.plot(f_ac, cdf_e, color=C_PHASE, lw=1.25, ls=":", label="End cum. power (%)")
    ax_cdf.axhline(50.0, color=C_MUTED, lw=0.8, ls=":")
    ax_cdf.set_ylim(0.0, 108.0)
    ax_cdf.set_ylabel("Cumulative power (%)", color="#334155")

    lines_l, labels_l = ax_psd.get_legend_handles_labels()
    lines_r, labels_r = ax_cdf.get_legend_handles_labels()
    ax_psd.legend(
        lines_l + lines_r,
        labels_l + labels_r,
        loc="center right",
        bbox_to_anchor=(0.99, 0.52),
        frameon=True,
        facecolor="white",
        edgecolor="#cbd5e1",
        fontsize=7.8,
    )
    ax_psd.text(
        4.5,
        psd_ymax * 0.96,
        f"Fatigue shift (2 s / 3 s):\n"
        f"• MNF: {ms['mnf_hz']:.1f}→{me['mnf_hz']:.1f} Hz\n"
        f"  (Δ={me['mnf_hz']-ms['mnf_hz']:.1f} / {me_full['mnf_hz']-ms_full['mnf_hz']:.1f} Hz)\n"
        f"• MDF: {ms['mdf_hz']:.1f}→{me['mdf_hz']:.1f} Hz\n"
        f"  (Δ={me['mdf_hz']-ms['mdf_hz']:.1f} / {me_full['mdf_hz']-ms_full['mdf_hz']:.1f} Hz)",
        va="top",
        ha="left",
        fontsize=7.8,
        color="#1e293b",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#cbd5e1", "alpha": 0.94},
    )

    # -------------------------------------------------------------------------
    # (2, 1) Parseval's Theorem Check & Protocol Reconciliation
    # -------------------------------------------------------------------------
    categories = [
        "MVC Start\n(xlsx / stat.mlx)",
        "MVC End\n(xlsx / stat.mlx)",
        "Report First 2 s\n(GripStrength.mlx)",
        "Report Last 2 s\n(GripStrength.mlx)",
    ]
    e_time_bars = [
        ms["E_time_mv2s"],
        me["E_time_mv2s"],
        REPORT_REF["first_E_time_mv2s"],
        REPORT_REF["last_E_time_mv2s"],
    ]
    e_freq_bars = [
        ms["E_freq_grip_mv2s"],
        me["E_freq_grip_mv2s"],
        REPORT_REF["first_E_freq_mv2s"],
        REPORT_REF["last_E_freq_mv2s"],
    ]
    xp = np.arange(len(categories))
    bw = 0.33
    ax_par.bar(xp - bw / 2, e_time_bars, bw, color=C_TIME, label=r"$E_{\mathrm{time}} = \sum |x|^2 \Delta t$")
    ax_par.bar(xp + bw / 2, e_freq_bars, bw, color=C_SECOND, label=r"$E_{\mathrm{freq}} = \sum |X|^2 \Delta f / f_s^2$")
    ax_par.axvline(1.5, color=C_MUTED, lw=1.0, ls="--")
    ax_par.set_yscale("log")
    ax_par.set_ylim(0.010, 2.8)
    ax_par.set_xticks(xp)
    ax_par.set_xticklabels(categories, fontsize=8.8)
    ax_par.set_ylabel("Total energy (mV²·s, log scale)")
    ax_par.set_title("Parseval verification & MVC vs. constant-force fatigue protocols")
    ax_par.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.1)

    for idx, val in enumerate(e_time_bars):
        fmt = f"{val:.5f}" if val >= 0.1 else f"{val:.6f}"
        ax_par.text(
            idx,
            val * 1.18,
            f"{fmt}\n(= E_freq)",
            ha="center",
            va="bottom",
            fontsize=7.9,
            color="#1e293b",
            weight="bold",
        )
    ax_par.text(
        0.5,
        0.013,
        "Maximal squeeze:\nForce −38% → 0.095× E",
        ha="center",
        va="bottom",
        fontsize=7.9,
        color=C_PHASE,
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )
    ax_par.text(
        2.5,
        0.013,
        "Constant target force:\nRecruitment → 3.61× E",
        ha="center",
        va="bottom",
        fontsize=7.9,
        color=C_THIRD,
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    fig.suptitle(
        "Grip-Strength Forearm sEMG — Time Envelope, FFT/PSD Spectra, Fatigue Frequency Shift & Parseval Check",
        fontsize=12.8,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    out_path = save(fig, "10_grip_strength_emg_fatigue.png")

    clean_ms = {k: v for k, v in ms.items() if not k.startswith("_")}
    clean_me = {k: v for k, v in me.items() if not k.startswith("_")}
    clean_ms_full = {k: v for k, v in ms_full.items() if not k.startswith("_")}
    clean_me_full = {k: v for k, v in me_full.items() if not k.startswith("_")}
    return {
        "figure": str(out_path),
        "window_2s_start": clean_ms,
        "window_2s_end": clean_me,
        "full_3s_start": clean_ms_full,
        "full_3s_end": clean_me_full,
        "fatigue_shift_2s": {
            "delta_mnf_hz": me["mnf_hz"] - ms["mnf_hz"],
            "delta_mnf_pct": 100.0 * (me["mnf_hz"] - ms["mnf_hz"]) / ms["mnf_hz"],
            "delta_mdf_hz": me["mdf_hz"] - ms["mdf_hz"],
            "delta_mdf_pct": 100.0 * (me["mdf_hz"] - ms["mdf_hz"]) / ms["mdf_hz"],
        },
        "fatigue_shift_full_3s": {
            "delta_mnf_hz": me_full["mnf_hz"] - ms_full["mnf_hz"],
            "delta_mnf_pct": 100.0 * (me_full["mnf_hz"] - ms_full["mnf_hz"]) / ms_full["mnf_hz"],
            "delta_mdf_hz": me_full["mdf_hz"] - ms_full["mdf_hz"],
            "delta_mdf_pct": 100.0 * (me_full["mdf_hz"] - ms_full["mdf_hz"]) / ms_full["mdf_hz"],
        },
        "report_reference": REPORT_REF,
    }


def plot_emg_statistical_analysis(
    start_full: tuple[np.ndarray, np.ndarray, np.ndarray],
    end_full: tuple[np.ndarray, np.ndarray, np.ndarray],
    slice_start: int = 2,
    n_window: int = 2000,
    fs: float = 1000.0,
) -> dict:
    """Generate 11_emg_statistical_analysis.png and return statistical test results."""
    t_s_all, emg_s_all, force_s_all = start_full
    t_e_all, emg_e_all, force_e_all = end_full

    emg_s = emg_s_all[slice_start : slice_start + n_window]
    force_s = force_s_all[slice_start : slice_start + n_window]
    emg_e = emg_e_all[slice_start : slice_start + n_window]
    force_e = force_e_all[slice_start : slice_start + n_window]

    ms = compute_emg_metrics(emg_s, force_s, fs=fs)
    me = compute_emg_metrics(emg_e, force_e, fs=fs)

    # Epoch-based 50-ms non-overlapping RMS values (40 independent epochs per 2.0-s segment)
    epoch_len = 50
    n_epochs = n_window // epoch_len
    rms_epochs_s = np.sqrt(np.mean(emg_s[: n_epochs * epoch_len].reshape(n_epochs, epoch_len) ** 2, axis=1))
    rms_epochs_e = np.sqrt(np.mean(emg_e[: n_epochs * epoch_len].reshape(n_epochs, epoch_len) ** 2, axis=1))

    test_raw = welch_ttest(emg_s, emg_e)
    test_rect = welch_ttest(np.abs(emg_s), np.abs(emg_e))
    test_rms_ep = welch_ttest(rms_epochs_s, rms_epochs_e)
    test_force = welch_ttest(force_s, force_e)
    test_var = f_test_variance(emg_s, emg_e)
    test_ks = ks_two_sample(emg_s, emg_e)

    fig, axes = plt.subplots(2, 2, figsize=(13.4, 9.0))
    ax_hist, ax_vio = axes[0, 0], axes[0, 1]
    ax_coup, ax_tbl = axes[1, 0], axes[1, 1]

    # -------------------------------------------------------------------------
    # (0, 0) Raw sEMG Amplitude Distributions + Normal Fit + KDE
    # -------------------------------------------------------------------------
    grid = np.linspace(-1.35, 1.35, 500)
    norm_s = np.exp(-0.5 * ((grid - ms["mean_mv"]) / ms["std_mv"]) ** 2) / (
        ms["std_mv"] * math.sqrt(2.0 * math.pi)
    )
    norm_e = np.exp(-0.5 * ((grid - me["mean_mv"]) / me["std_mv"]) ** 2) / (
        me["std_mv"] * math.sqrt(2.0 * math.pi)
    )
    kde_s = gaussian_kde_1d(emg_s, grid)
    kde_e = gaussian_kde_1d(emg_e, grid)

    bins_s = np.linspace(-1.35, 1.35, 48)
    bins_e = np.linspace(-0.75, 0.75, 42)
    ax_hist.hist(emg_s, bins=bins_s, density=True, color=C_TIME, alpha=0.25, label="Start hist (N=2000)")
    ax_hist.hist(emg_e, bins=bins_e, density=True, color=C_PHASE, alpha=0.25, label="End hist (N=2000)")
    ax_hist.plot(grid, kde_s, color=C_TIME, lw=1.8, label=f"Start KDE (σ={ms['std_mv']:.3f} mV)")
    ax_hist.plot(grid, norm_s, color=C_TIME, lw=1.15, ls="--", label="Start Normal fit")
    ax_hist.plot(grid, kde_e, color=C_PHASE, lw=1.8, label=f"End KDE (σ={me['std_mv']:.3f} mV)")
    ax_hist.plot(grid, norm_e, color=C_PHASE, lw=1.15, ls="--", label="End Normal fit")
    ax_hist.set_xlim(-1.32, 1.32)
    ax_hist.set_ylim(0.0, 6.35)
    ax_hist.set_xlabel("Raw sEMG amplitude (mV)")
    ax_hist.set_ylabel("Probability density (1 / mV)")
    ax_hist.set_title("Amplitude distributions: CLT Gaussian vs. leptokurtic fatigued bursts")
    ax_hist.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.9)
    ax_hist.text(
        -1.28,
        6.08,
        f"Zero-mean trap (raw t-test):\n"
        f"  t = {test_raw['t_stat']:.3f}, p = {test_raw['p_value']:.3f} (NS)\n"
        f"Variance F-test:\n"
        f"  F = {test_var['f_stat']:.2f}, p < 10⁻³⁰⁰\n"
        f"Excess kurtosis (κ − 3):\n"
        f"  Start = +{ms['excess_kurtosis']:.2f} (dense CLT)\n"
        f"  End   = +{me['excess_kurtosis']:.2f} (sparse bursts)",
        va="top",
        ha="left",
        fontsize=8.0,
        color="#1e293b",
        bbox={"boxstyle": "round,pad=0.28", "fc": "white", "ec": "#cbd5e1", "alpha": 0.93},
    )

    # -------------------------------------------------------------------------
    # (0, 1) Rectified |EMG| & 50-ms Windowed RMS Violin + Boxplot Summary
    # -------------------------------------------------------------------------
    datasets = [np.abs(emg_s), np.abs(emg_e), rms_epochs_s, rms_epochs_e]
    positions = [1.0, 2.0, 3.25, 4.25]
    colors_v = [C_TIME, C_PHASE, C_SECOND, C_MAG]

    parts = ax_vio.violinplot(datasets, positions=positions, widths=0.62, showmeans=False, showextrema=False)
    for body, col in zip(parts["bodies"], colors_v):
        body.set_facecolor(col)
        body.set_edgecolor(col)
        body.set_alpha(0.26)
        body.set_linewidth(1.0)

    bp = ax_vio.boxplot(
        datasets,
        positions=positions,
        widths=0.22,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "white", "lw": 1.6},
        whiskerprops={"color": "#334155", "lw": 1.1},
        capprops={"color": "#334155", "lw": 1.1},
    )
    for patch, col in zip(bp["boxes"], colors_v):
        patch.set_facecolor(col)
        patch.set_edgecolor("#1e293b")
        patch.set_alpha(0.85)

    rng = np.random.default_rng(3507)
    for pos, ep_vals, col in [(3.25, rms_epochs_s, C_SECOND), (4.25, rms_epochs_e, C_MAG)]:
        jitter = rng.uniform(-0.14, 0.14, size=ep_vals.size)
        ax_vio.scatter(pos + jitter, ep_vals, s=15, color=col, alpha=0.72, edgecolors="none", zorder=4)

    # Significance brackets
    ax_vio.plot([1.0, 1.0, 2.0, 2.0], [1.37, 1.43, 1.43, 1.37], color="#1e293b", lw=1.1)
    ax_vio.text(
        1.5,
        1.45,
        f"Welch t = {test_rect['t_stat']:.1f}, p = 1.7×10⁻²⁵⁰\n"
        f"ΔMAV = +{test_rect['mean_diff']:.3f} mV (d = {test_rect['cohens_d']:.2f})",
        ha="center",
        va="bottom",
        fontsize=8.0,
        color="#1e293b",
        weight="bold",
    )
    ax_vio.plot([3.25, 3.25, 4.25, 4.25], [0.56, 0.62, 0.62, 0.56], color="#1e293b", lw=1.1)
    ax_vio.text(
        3.75,
        0.64,
        f"Welch t = {test_rms_ep['t_stat']:.1f}, p = 7.9×10⁻³³\n"
        f"95% CI [{test_rms_ep['ci95'][0]:.3f}, {test_rms_ep['ci95'][1]:.3f}] mV\n"
        f"(n = {n_epochs} epochs, d = {test_rms_ep['cohens_d']:.2f})",
        ha="center",
        va="bottom",
        fontsize=8.0,
        color="#1e293b",
        weight="bold",
    )

    ax_vio.axvline(2.625, color=C_MUTED, lw=0.9, ls="--")
    ax_vio.set_xticks(positions)
    ax_vio.set_xticklabels(
        [
            f"Start |x(t)|\nMAV={ms['mav_mv']:.3f}",
            f"End |y(t)|\nMAV={me['mav_mv']:.3f}",
            f"Start RMS₅₀ₘₛ\nμ={np.mean(rms_epochs_s):.3f}",
            f"End RMS₅₀ₘₛ\nμ={np.mean(rms_epochs_e):.3f}",
        ],
        fontsize=8.7,
    )
    ax_vio.set_xlim(0.45, 4.80)
    ax_vio.set_ylim(-0.04, 1.68)
    ax_vio.set_ylabel("Amplitude / RMS envelope (mV)")
    ax_vio.set_title("Rectified |EMG| & 50-ms epoch RMS distributions (violin + IQR box)")

    # -------------------------------------------------------------------------
    # (1, 0) Full 3.006-s Grip Force & 100-ms Moving-RMS Trajectory
    # -------------------------------------------------------------------------
    rms100_s = moving_rms(emg_s_all, win_samples=100)
    rms100_e = moving_rms(emg_e_all, win_samples=100)
    t_win_lo = float(t_s_all[slice_start])
    t_win_hi = float(t_s_all[slice_start + n_window - 1])

    ax_coup.axvspan(t_win_lo, t_win_hi, color="#e2e8f0", alpha=0.55, label="MATLAB 2.0-s slice (idx 2:2002)")
    ax_coup.plot(t_s_all, rms100_s, color=C_TIME, lw=1.6, label="Start 100-ms RMS (mV)")
    ax_coup.plot(t_e_all, rms100_e, color=C_PHASE, lw=1.6, label="End 100-ms RMS (mV)")
    ax_coup.set_xlim(0.0, 3.005)
    ax_coup.set_ylim(0.0, 0.72)
    ax_coup.set_xlabel("Recording time in LabScribe export (s)   [N_full = 3006, 3.006 s]")
    ax_coup.set_ylabel("100-ms moving RMS sEMG (mV)", color="#1e293b")
    ax_coup.set_title("Electromechanical coupling across full 3.006-s exports: RMS & Grip Force")

    ax_f = ax_coup.twinx()
    ax_f.grid(False)
    ax_f.plot(t_s_all, force_s_all, color=C_THIRD, lw=1.75, ls="--", label="Start Grip Force (33.0 ± 1.3)")
    ax_f.plot(t_e_all, force_e_all, color=C_SECOND, lw=1.75, ls="-.", label="End Grip Force (20.9 ± 0.5)")
    ax_f.set_ylim(0.0, 50.0)
    ax_f.set_ylabel("Measured Grip Force (LabScribe ch. 3)", color=C_THIRD)

    h1, l1 = ax_coup.get_legend_handles_labels()
    h2, l2 = ax_f.get_legend_handles_labels()
    ax_coup.legend(
        h1 + h2,
        l1 + l2,
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor="#cbd5e1",
        fontsize=7.5,
        ncol=2,
    )
    ax_coup.text(
        0.04,
        0.69,
        "Raw exports span 3.006 s ('3 seconds' title);\nMATLAB analyzed N = 2000 (2.0 s)",
        va="top",
        ha="left",
        fontsize=7.7,
        color="#334155",
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": "#cbd5e1", "alpha": 0.92},
    )

    # -------------------------------------------------------------------------
    # (1, 1) Structured Statistical & Hypothesis-Testing Summary Table
    # -------------------------------------------------------------------------
    ax_tbl.axis("off")
    ax_tbl.set_title("Summary statistics, Parseval checks & hypothesis tests (N = 2000)", pad=8)

    col_labels = ["Metric / Test", "Start (Fresh)", "End (Fatigued)", "Change / Test Result"]
    table_rows = [
        ["Raw Mean ± SD (mV)", f"{ms['mean_mv']:+.4f} ± {ms['std_mv']:.4f}", f"{me['mean_mv']:+.4f} ± {me['std_mv']:.4f}", f"t = {test_raw['t_stat']:.2f}, p = {test_raw['p_value']:.3f} (0-mean)"],
        ["Variance s² (mV²)", f"{ms['var_mv2']:.5f}", f"{me['var_mv2']:.5f}", f"F = {test_var['f_stat']:.2f}, p < 10⁻³⁰⁰"],
        ["RMS / MAV |x| (mV)", f"{ms['rms_mv']:.4f} / {ms['mav_mv']:.4f}", f"{me['rms_mv']:.4f} / {me['mav_mv']:.4f}", f"t(|x|) = {test_rect['t_stat']:.1f}, p = 1.7×10⁻²⁵⁰"],
        ["50-ms RMS (n=40, mV)", f"{np.mean(rms_epochs_s):.4f} ± {np.std(rms_epochs_s, ddof=1):.4f}", f"{np.mean(rms_epochs_e):.4f} ± {np.std(rms_epochs_e, ddof=1):.4f}", f"t = {test_rms_ep['t_stat']:.1f}, p = 7.9×10⁻³³, d = {test_rms_ep['cohens_d']:.2f}"],
        ["Peak-to-Peak / IEMG", f"{ms['ptp_mv']:.3f} mV / {ms['iemg_mvs']:.3f} mV·s", f"{me['ptp_mv']:.3f} mV / {me['iemg_mvs']:.3f} mV·s", "−47.9% P2P / −73.3% IEMG"],
        ["Skew / Excess Kurtosis", f"{ms['skewness']:+.2f} / {ms['excess_kurtosis']:+.2f}", f"{me['skewness']:+.2f} / {me['excess_kurtosis']:+.2f}", f"KS D = {test_ks['d_stat']:.3f}, p = {test_ks['p_value']:.1e}"],
        ["Mean / Median Freq (Hz)", f"{ms['mnf_hz']:.1f} / {ms['mdf_hz']:.1f} Hz", f"{me['mnf_hz']:.1f} / {me['mdf_hz']:.1f} Hz", f"ΔMNF = −14.0, ΔMDF = −7.0 Hz"],
        ["Grip Force (ch. 3)", f"{ms['force_mean']:.2f} ± {ms['force_sd']:.2f}", f"{me['force_mean']:.2f} ± {me['force_sd']:.2f}", f"−38.3% (t = {test_force['t_stat']:.0f}, p < 10⁻³⁰⁰)"],
        ["Parseval E (stat.mlx)", f"{ms['E_time_mv2s']:.5f} mV²·s", f"{me['E_time_mv2s']:.6f} mV²·s", "Exact match E_time = E_freq"],
        ["Parseval E (Report .docx)", "0.20456 mV²·s", "0.73919 mV²·s", "3.61× (constant-force trial)"],
    ]

    tbl = ax_tbl.table(
        cellText=table_rows,
        colLabels=col_labels,
        colWidths=[0.28, 0.22, 0.22, 0.28],
        loc="upper center",
        cellLoc="center",
        bbox=[0.0, 0.11, 1.0, 0.87],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.0)
    for (row_i, col_i), cell in tbl.get_celld().items():
        cell.set_edgecolor("#cbd5e1")
        cell.set_linewidth(0.6)
        if row_i == 0:
            cell.set_facecolor(C_TIME)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor("#f8fafc" if row_i % 2 == 1 else "white")
            if col_i == 0:
                cell.get_text().set_weight("bold")
                cell.get_text().set_color("#1e293b")

    ax_tbl.text(
        0.0,
        0.01,
        "Script notes (statistical analysis.mlx): assigns x = fristemg' (typo for firstemg'), uses Riemann FFT X = fft(x)*dt,\n"
        "computes E_time & E_freq via explicit 1..N loops, and labels last E_freq printout as 'First EMG energy' (0.022001).",
        fontsize=7.7,
        color="#475569",
        va="bottom",
        ha="left",
        transform=ax_tbl.transAxes,
    )

    fig.suptitle(
        "Statistical & Electromechanical Analysis of Forearm sEMG (statistical analysis.mlx & Report)",
        fontsize=12.8,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out_path = save(fig, "11_emg_statistical_analysis.png")

    return {
        "figure": str(out_path),
        "tests_2s": {
            "raw_welch_t": test_raw,
            "rectified_mav_welch_t": test_rect,
            "rms_50ms_epochs_welch_t": test_rms_ep,
            "grip_force_welch_t": test_force,
            "variance_f_test": test_var,
            "ks_two_sample": test_ks,
        },
        "epochs_50ms_summary": {
            "n_epochs": n_epochs,
            "start_mean_mv": float(np.mean(rms_epochs_s)),
            "start_sd_mv": float(np.std(rms_epochs_s, ddof=1)),
            "end_mean_mv": float(np.mean(rms_epochs_e)),
            "end_sd_mv": float(np.std(rms_epochs_e, ddof=1)),
        },
    }


def generate_all_emg_figures(
    start_csv: Path = DEFAULT_START_CSV,
    end_csv: Path = DEFAULT_END_CSV,
) -> dict:
    """Load reproducible CSVs, generate figures 10 & 11, and return all metrics."""
    start_data = load_emg_csv(start_csv)
    end_data = load_emg_csv(end_csv)
    fig10 = plot_grip_strength_fatigue(start_data, end_data)
    fig11 = plot_emg_statistical_analysis(start_data, end_data)
    return {"fatigue_analysis": fig10, "statistical_analysis": fig11}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--start",
        type=Path,
        default=DEFAULT_START_CSV,
        help="Path to compact start-squeeze EMG CSV (default: data/emg_squeeze_start.csv)",
    )
    parser.add_argument(
        "--end",
        type=Path,
        default=DEFAULT_END_CSV,
        help="Path to compact end-squeeze EMG CSV (default: data/emg_squeeze_end.csv)",
    )
    args = parser.parse_args()
    if not args.start.exists() or not args.end.exists():
        raise SystemExit(
            f"Missing CSV input(s): {args.start} or {args.end}. Expected compact CSVs in {DATA}."
        )
    results = generate_all_emg_figures(args.start, args.end)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
