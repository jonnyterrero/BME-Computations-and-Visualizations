#!/usr/bin/env python3
"""Regenerate BME 3507C Fourier, convolution, and quiz figures.

Angular-frequency convention used for the closed-form transforms
(engineering form, ω in rad/s):

    cos(ω0 t) <-> π [δ(ω-ω0) + δ(ω+ω0)]
    sin(ω0 t) <-> -jπ [δ(ω-ω0) - δ(ω+ω0)]

A pulse of amplitude A on [-T, T] has

    X(ω) = 2 A sin(ω T) / ω ,   X(0) = 2 A T
         = A * 2T * sinc(ω T / π)     with sinc(x) = sin(π x)/(π x).

Run from the repository root:

    python visualizations/bme3507c-fourier-convolution/generate_figures.py

The alpha/beta figure needs the course export
``sophia1eyesclosed_Export_alpha_beta.txt`` (tab-separated Alpha, Beta).
Pass it with --biosignal. Grip-strength and statistical-analysis EMG
arrays are not in that export; those scripts are not plotted.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
PI = np.pi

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


def save(fig: plt.Figure, name: str) -> Path:
    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / name
    fig.savefig(path)
    plt.close(fig)
    return path


def weight_text(coefficient: complex) -> str:
    """Pretty-print a coefficient that is an integer multiple of π,  jπ, or -jπ."""
    scale = coefficient / PI
    real, imag = float(np.real(scale)), float(np.imag(scale))
    if abs(imag) < 1e-9:
        n = int(round(real))
        return rf"${n}\pi$" if n < 0 else rf"${n}\pi$"
    n = int(round(imag))
    if n > 0:
        return rf"$+j\,{n}\pi$" if n != 1 else r"$+j\,\pi$"
    n = abs(n)
    return rf"$-j\,{n}\pi$" if n != 1 else r"$-j\,\pi$"


def sinusoid_pair(name: str, title: str, terms: list[tuple[str, float, float]], t_max: float) -> dict:
    """Plot one sum of A cos(ωt) or B sin(ωt).

    terms: list of (kind, amplitude, omega) with kind in {'cos', 'sin'}.
    """
    t = np.linspace(0.0, t_max, 4000)
    x = np.zeros_like(t)
    impulses: list[tuple[float, complex]] = []
    for kind, amp, omega in terms:
        if kind == "cos":
            x += amp * np.cos(omega * t)
            impulses.append((omega, amp * PI + 0j))
            impulses.append((-omega, amp * PI + 0j))
        elif kind == "sin":
            x += amp * np.sin(omega * t)
            # -j π A at +ω, +j π A at -ω
            impulses.append((omega, -1j * amp * PI))
            impulses.append((-omega, 1j * amp * PI))
        else:
            raise ValueError(kind)
    impulses.sort(key=lambda item: item[0])

    fig, axes = plt.subplots(
        2, 2, figsize=(11.2, 7.6), gridspec_kw={"height_ratios": [1.05, 1.15]}
    )
    ax_time = axes[0, 0]
    ax_blank = axes[0, 1]
    ax_mag = axes[1, 0]
    ax_phase = axes[1, 1]
    ax_blank.axis("off")

    ax_time.plot(t, x, color=C_TIME, lw=1.4)
    ax_time.set_xlabel("t (s)")
    ax_time.set_ylabel("x(t)")
    ax_time.set_title("Time signal")
    ax_time.set_xlim(0, t_max)

    # Closed-form line list sits beside the time plot.
    lines = [title, "", "Complex weights of δ(ω):"]
    for omega, coeff in impulses:
        mag = abs(coeff)
        phase = float(np.angle(coeff))
        lines.append(
            f"ω = {omega:g}   {weight_text(coeff)}    |w| = {mag:.4f}    arg = {phase:.4f} rad"
        )
    ax_blank.text(
        0.0,
        0.95,
        "\n".join(lines),
        transform=ax_blank.transAxes,
        va="top",
        ha="left",
        family="DejaVu Sans",
        fontsize=10,
        linespacing=1.45,
    )

    omegas = np.array([w for w, _ in impulses])
    coeffs = np.array([c for _, c in impulses])
    mags = np.abs(coeffs)
    phases = np.angle(coeffs)
    pad = 0.18 * (omegas.max() - omegas.min())
    xlim = (omegas.min() - pad, omegas.max() + pad)

    markerline, stemlines, baseline = ax_mag.stem(omegas, mags, basefmt="k-", linefmt="C0-", markerfmt="o")
    plt.setp(stemlines, color=C_MAG, linewidth=1.6)
    plt.setp(markerline, color=C_MAG, markersize=7)
    plt.setp(baseline, color="black", linewidth=0.8)
    span = mags.max() * 0.16
    for omega, coeff, mag in zip(omegas, coeffs, mags):
        ax_mag.annotate(
            weight_text(coeff),
            (omega, mag),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            va="bottom",
            fontsize=9,
            color=C_MAG,
        )
    ax_mag.set_xlim(*xlim)
    ax_mag.set_ylim(0, mags.max() + span)
    ax_mag.set_xlabel("ω (rad/s)")
    ax_mag.set_ylabel("|weight of δ(ω)|")
    ax_mag.set_title("Magnitude of the impulse weights")

    markerline, stemlines, baseline = ax_phase.stem(
        omegas, phases, basefmt="k-", linefmt="C0-", markerfmt="o"
    )
    plt.setp(stemlines, color=C_PHASE, linewidth=1.6)
    plt.setp(markerline, color=C_PHASE, markersize=7)
    plt.setp(baseline, color="black", linewidth=0.8)
    ax_phase.set_xlim(*xlim)
    ax_phase.set_ylim(-PI, PI)
    ax_phase.set_yticks([-PI / 2, 0, PI / 2])
    ax_phase.set_yticklabels([r"$-\pi/2$", "0", r"$+\pi/2$"])
    ax_phase.set_xlabel("ω (rad/s)")
    ax_phase.set_ylabel("arg(weight) (rad)")
    ax_phase.set_title("Phase of the impulse weights")

    fig.suptitle(title, fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, name)

    return {
        "signal": title,
        "impulses": [
            {
                "omega": float(omega),
                "weight": weight_text(coeff),
                "magnitude": float(abs(coeff)),
                "phase_rad": float(np.angle(coeff)),
            }
            for omega, coeff in impulses
        ],
    }


def pulse_problem() -> dict:
    """Problem 2: amplitude 20 on [-4, 4] s."""
    A, T = 20.0, 4.0
    t = np.linspace(-8, 8, 2000)
    x = np.where(np.abs(t) <= T, A, 0.0)
    omega = np.linspace(-4, 4, 4001)
    # 40 sin(4ω)/ω, with the removable singularity filled by 160.
    X = np.empty_like(omega)
    nonzero = np.abs(omega) > 1e-8
    X[nonzero] = 2 * A * np.sin(omega[nonzero] * T) / omega[nonzero]
    X[~nonzero] = 2 * A * T
    mag = np.abs(X)
    phase = np.angle(X)
    # Phase is undefined at the exact zeros of the sinc.
    phase[mag < 1e-6] = np.nan

    fig, axes = plt.subplots(3, 1, figsize=(10.2, 8.4), sharex=False)
    axes[0].plot(t, x, color=C_TIME, lw=1.8)
    axes[0].set_xlim(-8, 8)
    axes[0].set_ylim(-1, 24)
    axes[0].set_xlabel("t (s)")
    axes[0].set_ylabel("x(t)")
    axes[0].set_title("Pulse  x(t) = 20  for  |t| ≤ 4 s,   else 0")

    axes[1].plot(omega, mag, color=C_MAG, lw=1.6)
    axes[1].scatter([0], [160], color=C_SECOND, zorder=3)
    axes[1].annotate(
        "X(0) = 160",
        (0, 160),
        textcoords="offset points",
        xytext=(12, -16),
        color=C_SECOND,
        fontsize=10,
    )
    axes[1].set_xlim(-4, 4)
    axes[1].set_ylim(0, 185)
    axes[1].set_xlabel("ω (rad/s)")
    axes[1].set_ylabel("|X(ω)|")
    axes[1].set_title(r"$X(\omega)=40\sin(4\omega)/\omega = 160\,\mathrm{sinc}(4\omega/\pi)$")

    # Drop the vertical segments that plot() draws across phase jumps.
    phase_draw = phase.copy()
    jumps = np.where(np.abs(np.diff(np.nan_to_num(phase_draw, nan=0.0))) > 1.0)[0]
    phase_draw[jumps] = np.nan
    axes[2].plot(omega, phase_draw, color=C_PHASE, lw=1.3)
    axes[2].set_xlim(-4, 4)
    axes[2].set_ylim(-0.4, PI + 0.4)
    axes[2].set_yticks([0, PI])
    axes[2].set_yticklabels(["0", r"$\pi$"])
    axes[2].set_xlabel("ω (rad/s)")
    axes[2].set_ylabel("arg X(ω) (rad)")
    axes[2].set_title("Phase (0 on positive lobes, π on negative lobes; undefined at zeros)")

    fig.tight_layout()
    save(fig, "02_pulse_A20_from_-4_to_4.png")
    return {"A": A, "T": T, "X0": float(X[np.argmin(np.abs(omega))])}


def three_tone_fft() -> dict:
    """fourier_of_sinusoids_v3.mlx: 3 cos(2π 60 t) + 7 sin(2π 120 t) + 5 cos(2π 180 t)."""
    fs, total_time = 500.0, 2.0
    N = int(fs * total_time)
    dt = 1.0 / fs
    t = np.arange(N) * dt
    x = (
        3 * np.cos(2 * PI * 60 * t)
        + 7 * np.sin(2 * PI * 120 * t)
        + 5 * np.cos(2 * PI * 180 * t)
    )
    X = np.fft.fft(x) * dt
    df = fs / N
    f = np.arange(N) * df
    half = N // 2
    mag = np.abs(X[:half])
    e_time = float(np.sum(x**2) * dt)
    e_freq = float(np.sum(np.abs(X) ** 2) * df)

    peaks = {}
    for hz in (60, 120, 180):
        k = int(round(hz / df))
        peaks[hz] = float(mag[k])

    t_dense = np.linspace(0, 0.1, 4000)
    x_dense = (
        3 * np.cos(2 * PI * 60 * t_dense)
        + 7 * np.sin(2 * PI * 120 * t_dense)
        + 5 * np.cos(2 * PI * 180 * t_dense)
    )
    fig, axes = plt.subplots(2, 1, figsize=(10.2, 6.8))
    axes[0].plot(t_dense, x_dense, color=C_TIME, lw=1.1)
    axes[0].set_xlim(0, 0.1)
    axes[0].set_xlabel("t (s)")
    axes[0].set_ylabel("x(t)")
    axes[0].set_title(r"$x(t)=3\cos(2\pi\cdot 60 t)+7\sin(2\pi\cdot 120 t)+5\cos(2\pi\cdot 180 t)$")

    axes[1].stem(f[:half], mag, linefmt="C0-", markerfmt=" ", basefmt="k-")
    axes[1].set_xlim(0, 250)
    axes[1].set_ylim(0, 9.2)
    axes[1].set_xlabel("f (Hz)")
    axes[1].set_ylabel("|X(f)|   (X = fft(x) · dt)")
    axes[1].set_title(
        f"Spectrum at fs = 500 Hz, N = 1000    E_time = {e_time:.4f}    E_freq = {e_freq:.4f}"
    )
    offsets = {60: (0, 8), 120: (18, 4), 180: (0, 8)}
    for hz, height in peaks.items():
        dx, dy = offsets[hz]
        axes[1].annotate(
            f"{hz} Hz,  {height:.3f}",
            (hz, height),
            textcoords="offset points",
            xytext=(dx, dy),
            ha="center",
            fontsize=8,
            color=C_MAG,
        )
    fig.tight_layout()
    save(fig, "03_three_sinusoids_fft.png")
    return {"E_time": e_time, "E_freq": e_freq, "peaks_Hz": peaks, "N": N, "fs": fs}


def rect_pulse_fft() -> dict:
    """pulse_of_fourier.m and fourier_of_sinusoids_v2.mlx: A=3 on [0, 2) s."""
    fs, total_time = 100.0, 20.0
    N = int(fs * total_time)
    dt = 1.0 / fs
    t = np.arange(N) * dt
    x = np.where((t >= 0) & (t < 2), 3.0, 0.0)
    X = np.fft.fft(x) * dt
    df = fs / N
    f = np.arange(N) * df
    e_time = float(dt * np.sum(np.abs(x) ** 2))
    e_freq = float(df * np.sum(np.abs(X) ** 2))
    # The earlier live script sums |x|^2 * df, which is not Parseval.
    e_freq_buggy = float(df * np.sum(np.abs(x) ** 2))

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 6.8))
    axes[0, 0].plot(t, x, color=C_TIME, lw=1.5)
    axes[0, 0].set_xlim(0, 20)
    axes[0, 0].set_ylim(0, 3.4)
    axes[0, 0].set_xlabel("t (s)")
    axes[0, 0].set_ylabel("x(t)")
    axes[0, 0].set_title("Rectangular pulse  A = 3,  0 ≤ t < 2 s")

    axes[0, 1].plot(t, np.abs(x) ** 2, color=C_SECOND, lw=1.5)
    axes[0, 1].set_xlim(0, 20)
    axes[0, 1].set_ylim(0, 10)
    axes[0, 1].set_xlabel("t (s)")
    axes[0, 1].set_ylabel("|x(t)|²")
    axes[0, 1].set_title(f"Energy density in time    E = {e_time:.4f}")

    axes[1, 0].plot(f, np.abs(X), color=C_MAG, lw=1.2)
    axes[1, 0].set_xlim(0, 10)
    axes[1, 0].set_ylim(0, 6.4)
    axes[1, 0].set_xlabel("f (Hz)")
    axes[1, 0].set_ylabel("|X(f)|")
    axes[1, 0].set_title(f"Magnitude spectrum    X(0) = {np.abs(X[0]):.4f}")

    axes[1, 1].plot(f, np.abs(X) ** 2, color=C_PHASE, lw=1.2)
    axes[1, 1].set_xlim(0, 10)
    axes[1, 1].set_xlabel("f (Hz)")
    axes[1, 1].set_ylabel("|X(f)|²")
    axes[1, 1].set_title(f"Energy density in frequency    E = {e_freq:.4f}")
    fig.tight_layout()
    save(fig, "04_rect_pulse_A3_fft_energy.png")
    return {
        "E_time": e_time,
        "E_freq": e_freq,
        "E_freq_mlx_formula": e_freq_buggy,
        "X0": float(np.abs(X[0])),
    }


def convolution_exponential() -> dict:
    """convolution_pulse.m: ramp-flat pulse convolved with e^{-t} u(t)."""
    N, dt = 2000, 0.01
    t = np.arange(N) * dt
    h = np.exp(-t)
    x = np.zeros_like(t)
    x[t < 5] = 4 * t[t < 5]
    x[(t >= 5) & (t < 10)] = 20.0
    y_full = np.convolve(x, h) * dt
    ty = np.arange(y_full.size) * dt

    # Same sum as convolution_pulse_loop.m, truncated to N samples.
    y_loop = np.zeros(N)
    for k in range(N):
        acc = 0.0
        for ell in range(k + 1):
            h_index = k - ell
            if 0 <= h_index < N:
                acc += x[ell] * h[h_index] * dt
        y_loop[k] = acc

    def y_closed(tt: np.ndarray) -> np.ndarray:
        out = np.zeros_like(tt, dtype=float)
        m1 = (tt >= 0) & (tt <= 5)
        m2 = (tt > 5) & (tt <= 10)
        m3 = tt > 10
        out[m1] = 4 * (tt[m1] - 1 + np.exp(-tt[m1]))
        out[m2] = 20 - 4 * np.exp(5 - tt[m2]) + 4 * np.exp(-tt[m2])
        out[m3] = 20 * np.exp(10 - tt[m3]) - 4 * np.exp(5 - tt[m3]) + 4 * np.exp(-tt[m3])
        return out

    err = float(np.max(np.abs(y_full[:N] - y_closed(t))))
    loop_err = float(np.max(np.abs(y_loop - y_full[:N])))
    k_peak = int(np.argmax(y_full[:N]))

    fig, axes = plt.subplots(3, 1, figsize=(10.2, 8.0), sharex=True)
    axes[0].plot(t, x, color=C_TIME, lw=1.6)
    axes[0].set_ylim(0, 25)
    axes[0].set_ylabel("x(t)")
    axes[0].set_title("Input pulse: ramp 4t on [0, 5), amplitude 20 on [5, 10)")
    axes[1].plot(t, h, color=C_SECOND, lw=1.6)
    axes[1].set_ylabel("h(t)")
    axes[1].set_title(r"Impulse response  $h(t)=e^{-t}$ for $t\geq 0$")
    axes[2].plot(ty, y_full, color=C_PHASE, lw=1.6, label="conv(x, h) · dt")
    axes[2].plot(t, y_closed(t), color="black", lw=1.0, ls="--", label="closed form")
    axes[2].set_ylabel("y(t)")
    axes[2].set_xlabel("t (s)")
    axes[2].set_title(
        f"Convolution    peak {y_full[k_peak]:.3f} at t = {ty[k_peak]:.2f} s"
    )
    axes[2].legend(frameon=False)
    for ax in axes:
        ax.set_xlim(0, 20)
    fig.tight_layout()
    save(fig, "05_convolution_ramp_pulse_exponential.png")
    return {
        "peak": float(y_full[k_peak]),
        "t_peak": float(ty[k_peak]),
        "max_abs_err_vs_closed": err,
        "max_abs_err_loop_vs_conv": loop_err,
        "y_at_10": float(y_closed(np.array([10.0]))[0]),
    }


def convolution_notes_trapezoid() -> dict:
    """Lecture notes: unit-height pulses of width 2 and width 1."""
    t = np.linspace(-1, 5, 1200)
    x = np.where((t >= 0) & (t < 2), 1.0, 0.0)
    h = np.where((t >= 0) & (t < 1), 1.0, 0.0)
    y = np.zeros_like(t)
    m = (t >= 0) & (t < 1)
    y[m] = t[m]
    m = (t >= 1) & (t < 2)
    y[m] = 1.0
    m = (t >= 2) & (t < 3)
    y[m] = 3 - t[m]

    fig, axes = plt.subplots(3, 1, figsize=(10.0, 7.6), sharex=True)
    axes[0].plot(t, x, color=C_TIME, lw=1.8)
    axes[0].set_ylabel("x(t)")
    axes[0].set_title("Input  x(t) = 1 on [0, 2), else 0")
    axes[1].plot(t, h, color=C_SECOND, lw=1.8)
    axes[1].set_ylabel("h(t)")
    axes[1].set_title("Impulse response  h(t) = 1 on [0, 1), else 0")
    axes[2].plot(t, y, color=C_PHASE, lw=1.8)
    axes[2].set_ylabel("y(t)")
    axes[2].set_xlabel("t (s)")
    axes[2].set_title("y = x ∗ h :  t on [0,1),  1 on [1,2),  3−t on [2,3),  0 elsewhere")
    for ax in axes:
        ax.set_xlim(-0.5, 4.5)
        ax.set_ylim(-0.1, 1.35)
    fig.tight_layout()
    save(fig, "06_convolution_notes_unequal_rects.png")
    return {"plateau": 1.0, "support": (0.0, 3.0)}


def signals_intro() -> None:
    """signals_intro_v1*.mlx and two_step_unit_function.mlx example."""
    N, dt = 1000, 0.001
    t = np.arange(N) * dt
    sine = 3 * np.sin(2 * PI * 20 * t)
    x1 = 1.0 * (t >= 0.3)
    x2 = 1.0 * (t >= 0.6)
    pulse = x1 - x2
    gated = pulse * sine
    damped = sine * np.exp(-5 * t)

    fig, axes = plt.subplots(3, 2, figsize=(11.0, 8.2), sharex=True)
    axes[0, 0].plot(t, sine, color=C_TIME, lw=1.2)
    axes[0, 0].set_title(r"$x(t)=3\sin(2\pi\cdot 20\, t)$")
    axes[0, 1].plot(t, x1, color=C_TIME, lw=1.6, label="step on at 0.3 s")
    axes[0, 1].plot(t, x2, color=C_SECOND, lw=1.6, label="step on at 0.6 s")
    axes[0, 1].legend(frameon=False, fontsize=8)
    axes[0, 1].set_title("Two unit steps")
    axes[1, 0].plot(t, pulse, color=C_MAG, lw=1.6)
    axes[1, 0].set_ylim(-0.2, 1.2)
    axes[1, 0].set_title("Rectangular pulse = step(0.3) − step(0.6)")
    axes[1, 1].plot(t, gated, color=C_PHASE, lw=1.2)
    axes[1, 1].set_title(r"Pulse windowing the 20 Hz sine")
    axes[2, 0].plot(t, damped, color=C_THIRD, lw=1.2)
    axes[2, 0].set_title(r"$3\sin(2\pi\cdot 20 t)\,e^{-5t}$")
    # two_step_unit_function example, including the hard-coded t0=0.3, t1=0.6
    axes[2, 1].plot(t, pulse, color=C_TIME, lw=1.8)
    axes[2, 1].set_ylim(-0.2, 1.2)
    axes[2, 1].set_title("two_step_unit_function(0.3, 0.6, 1)")
    for ax in axes.ravel():
        ax.set_xlim(0, 1)
        ax.set_xlabel("t (s)")
        ax.set_ylabel("amplitude")
    fig.tight_layout()
    save(fig, "07_signals_intro_steps_and_sine.png")


def quiz_matrices() -> dict:
    """Matlab quiz PDF exercises 1–3, the same constructions as the live scripts."""
    x = np.array([8, 25, 60, 46, 6, 91, 18, 13, 89, 20, 72, 27, 84, 10, 59, 33, 2])
    y = x[(x >= 14) & (x <= 42)]
    n = 7
    anti = 3 * np.ones((n, n))
    for i in range(n):
        anti[i, n - i - 1] = 7

    rows, cols = 5, 7
    grow = np.zeros((rows, cols))
    grow[0, :] = np.arange(1, cols + 1)
    for i in range(1, rows):
        grow[i, :] = 3 * grow[i - 1, :]
    grow[:, 1] = 2
    grow[:, cols - 2] = cols - 1

    fig = plt.figure(figsize=(11.4, 7.2))
    ax0 = fig.add_subplot(2, 1, 1)
    colors = ["#0f4c5c" if 14 <= val <= 42 else "#d6d3d1" for val in x]
    ax0.bar(np.arange(x.size), x, color=colors, width=0.8)
    ax0.set_xticks(np.arange(x.size))
    ax0.set_xticklabels([str(v) for v in x], rotation=0)
    ax0.set_ylabel("value")
    ax0.set_xlabel("element of x (teal bars are inside [14, 42])")
    ax0.set_title(f"Quiz 1    count = {y.size}    y = {'  '.join(str(int(v)) for v in y)}")

    ax1 = fig.add_subplot(2, 2, 3)
    ax2 = fig.add_subplot(2, 2, 4)
    for ax, mat, title in (
        (ax1, anti, "Quiz 2    7s on the anti-diagonal, 3s elsewhere"),
        (ax2, grow, "Quiz 3    column index, then ×3 down; columns 2 and 6 fixed"),
    ):
        im = ax.imshow(mat, cmap="Blues")
        ax.set_xticks(range(mat.shape[1]))
        ax.set_yticks(range(mat.shape[0]))
        ax.set_xticklabels([str(c) for c in range(1, mat.shape[1] + 1)])
        ax.set_yticklabels([str(r) for r in range(1, mat.shape[0] + 1)])
        ax.set_xlabel("column")
        ax.set_ylabel("row")
        ax.set_title(title, fontsize=10)
        ax.grid(False)
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                val = mat[i, j]
                text = str(int(val)) if float(val).is_integer() else f"{val:g}"
                ax.text(j, i, text, ha="center", va="center", color="black", fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    save(fig, "08_matlab_quiz_vector_and_matrices.png")
    return {"count": int(y.size), "y": [int(v) for v in y], "anti_corner": int(anti[0, -1])}


def biosignals(path: Path) -> dict:
    """FT_Biosignals_1.mlx using sophia1eyesclosed_Export_alpha_beta.txt."""
    data = np.loadtxt(path, skiprows=1)
    alpha, beta = data[:, 0], data[:, 1]
    fs = 200.0
    N = alpha.size
    dt = 1.0 / fs
    t = np.arange(N) * dt
    df = fs / N
    f = np.arange(N) * df

    def spectrum(sig: np.ndarray) -> tuple[np.ndarray, float, float, float]:
        spec = np.fft.fft(sig)
        mag = np.abs(spec) / N
        e_time = float(np.sum(np.abs(sig) ** 2) * dt)
        e_freq = float(np.sum(np.abs(spec) ** 2) * df / (fs**2))
        # Alpha cell in the live script sums |x|^2 instead of |X|^2.
        e_buggy = float(np.sum(np.abs(sig) ** 2) * df / (fs**2))
        return mag, e_time, e_freq, e_buggy

    a_mag, a_et, a_ef, a_bug = spectrum(alpha)
    b_mag, b_et, b_ef, _ = spectrum(beta)
    half = slice(0, N // 2)

    def peak_in(mag: np.ndarray, lo: float, hi: float) -> tuple[float, float]:
        band = (f >= lo) & (f <= hi)
        k = int(np.argmax(np.where(band, mag, 0.0)))
        return float(f[k]), float(mag[k])

    a_f, a_pk = peak_in(a_mag, 0.5, 50)
    b_f, b_pk = peak_in(b_mag, 0.5, 50)
    a_band_f, a_band_pk = peak_in(a_mag, 8, 12)
    b_band_f, b_band_pk = peak_in(b_mag, 13, 30)

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 7.0))
    axes[0, 0].plot(t, alpha, color=C_TIME, lw=0.9)
    axes[0, 0].set_title("Alpha export, time")
    axes[0, 0].set_xlabel("t (s)")
    axes[0, 0].set_ylabel("amplitude")
    axes[0, 1].plot(f[half], a_mag[half], color=C_MAG, lw=1.0)
    axes[0, 1].axvline(a_band_f, color=C_SECOND, lw=0.8, ls="--")
    axes[0, 1].set_xlim(0, 50)
    axes[0, 1].set_title(f"Alpha spectrum    8–12 Hz peak {a_band_pk:.3g} at {a_band_f:.1f} Hz")
    axes[0, 1].set_xlabel("f (Hz)")
    axes[0, 1].set_ylabel("|FFT| / N")
    axes[1, 0].plot(t, beta, color=C_SECOND, lw=0.9)
    axes[1, 0].set_title("Beta export, time")
    axes[1, 0].set_xlabel("t (s)")
    axes[1, 0].set_ylabel("amplitude")
    axes[1, 1].plot(f[half], b_mag[half], color=C_PHASE, lw=1.0)
    axes[1, 1].axvline(b_band_f, color=C_MAG, lw=0.8, ls="--")
    axes[1, 1].set_xlim(0, 50)
    axes[1, 1].set_title(f"Beta spectrum    13–30 Hz peak {b_band_pk:.3g} at {b_band_f:.1f} Hz")
    axes[1, 1].set_xlabel("f (Hz)")
    axes[1, 1].set_ylabel("|FFT| / N")
    fig.suptitle(
        f"FT_Biosignals_1    N={N}, fs={fs:.0f} Hz    "
        f"Eα time {a_et:.6g} / freq {a_ef:.6g}    Eβ time {b_et:.6g} / freq {b_ef:.6g}",
        fontsize=11,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    save(fig, "09_alpha_beta_biosignals.png")
    return {
        "N": int(N),
        "fs": fs,
        "alpha_E_time": a_et,
        "alpha_E_freq": a_ef,
        "alpha_E_freq_as_written": a_bug,
        "alpha_low_peak_Hz": a_f,
        "alpha_low_peak_mag": a_pk,
        "alpha_band_peak_Hz": a_band_f,
        "alpha_band_peak_mag": a_band_pk,
        "beta_E_time": b_et,
        "beta_E_freq": b_ef,
        "beta_low_peak_Hz": b_f,
        "beta_low_peak_mag": b_pk,
        "beta_band_peak_Hz": b_band_f,
        "beta_band_peak_mag": b_band_pk,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--biosignal",
        type=Path,
        default=None,
        help="Path to sophia1eyesclosed_Export_alpha_beta.txt",
    )
    args = parser.parse_args()

    results = []
    results.append(
        sinusoid_pair(
            "01a_12cos7t_plus_8sin13t.png",
            r"$x(t)=12\cos(7t)+8\sin(13t)$",
            [("cos", 12, 7), ("sin", 8, 13)],
            t_max=2 * PI,
        )
    )
    results.append(
        sinusoid_pair(
            "01b_5sin24t_plus_15cos82t.png",
            r"$x(t)=5\sin(24t)+15\cos(82t)$",
            [("sin", 5, 24), ("cos", 15, 82)],
            t_max=1.0,
        )
    )
    results.append(
        sinusoid_pair(
            "01c_4sin17t_plus_3sin63t.png",
            r"$x(t)=4\sin(17t)+3\sin(63t)$",
            [("sin", 4, 17), ("sin", 3, 63)],
            t_max=1.2,
        )
    )
    pulse = pulse_problem()
    tones = three_tone_fft()
    rect = rect_pulse_fft()
    conv = convolution_exponential()
    trap = convolution_notes_trapezoid()
    signals_intro()
    quiz = quiz_matrices()
    bio = biosignals(args.biosignal) if args.biosignal else None

    print("PULSE", pulse)
    print("TONES", tones)
    print("RECT", rect)
    print("CONV", conv)
    print("TRAP", trap)
    print("QUIZ", quiz)
    print("BIO", bio)
    for item in results:
        print("SIN", item["signal"])
        for imp in item["impulses"]:
            print(
                f"  w={imp['omega']:g}  {imp['weight']}  "
                f"|w|={imp['magnitude']:.6f}  arg={imp['phase_rad']:.6f}"
            )


if __name__ == "__main__":
    main()
