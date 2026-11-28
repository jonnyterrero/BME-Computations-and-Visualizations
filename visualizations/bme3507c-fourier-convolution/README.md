# BME 3507C — Signals and Systems: Fourier Transform, Convolution & Biosignal Visualizations

Visualizations, analytical derivations, experimental biosignal analyses, and an interactive browser workbench for the **Signals and Systems (BME 3507C, Spring 2026)** MATLAB exercises and laboratory reports:

- **Interactive Explorer (`index.html`)**: [Open `visualizations/bme3507c-fourier-convolution/index.html`](./index.html) (or on GitHub Pages at [`jonnyterrero.github.io/BME-Computations-and-Visualizations/visualizations/bme3507c-fourier-convolution/index.html`](https://jonnyterrero.github.io/BME-Computations-and-Visualizations/visualizations/bme3507c-fourier-convolution/index.html)) — a zero-build HTML5/CSS/JS interactive explorer featuring live sliders and real experimental datasets (`interactive/biosignal-data.js`) across 6 tabs:
  1. **Sinusoid FTs (`01a`–`01c`)**: Two-tone continuous-time Fourier impulse pairs with live magnitude and phase stem plots.
  2. **Pulses, Sinc & Parseval (`02`, `04`)**: Symmetric and causal rectangular pulses, $\mathrm{sinc}$ zero crossings, and Parseval energy verification.
  3. **Sliding-Window Convolution (`05`–`06`)**: Interactive $t_0$ time-shift slider showing $x(\tau)$, flipped $h(t_0-\tau)$, integrand overlap $x(\tau)h(t_0-\tau)$, and exact piecewise closed-form output $y(t)$.
  4. **Three-Tone FFT, Signals Intro & MATLAB Quiz (`03`, `07`–`08`)**: Interactive multi-tone DFT scaling ($X = \mathrm{fft}(x)\cdot\Delta t$), unit-step windowing, and quiz matrix constructions.
  5. **EEG Alpha/Beta & Forearm Grip-Strength sEMG Fatigue (`09`, `09b`, `10`, `11`)**: Real-time DFT and envelope analysis on `sophia1eyesclosed_Export_alpha_beta.txt` and LabScribe grip-squeeze exports (`emg_squeeze_start.csv`, `emg_squeeze_end.csv`).
  6. **All 14 Figures Gallery (`01a`–`11`)**: Full-resolution 170-DPI publication figures with lightbox zoom.

## Regenerating All 14 Figures

All 14 PNGs (`01a` through `11`) are generated reproducibly from the repository root with zero external arguments required:

```bash
python3 visualizations/bme3507c-fourier-convolution/generate_figures.py
```

Individual biosignal and sEMG modules can also be run directly:

```bash
python3 visualizations/bme3507c-fourier-convolution/ft_biosignals_figures.py
python3 visualizations/bme3507c-fourier-convolution/emg_grip_figures.py
```

---

## 1. Continuous-Time Fourier Transform Convention & Worked Problems (`01a`–`02`)

Angular frequency $\omega$ is in $\text{rad/s}$. Using Euler's identities and $e^{j\omega_0 t} \leftrightarrow 2\pi\,\delta(\omega - \omega_0)$:

$$\cos(\omega_0 t) \;\leftrightarrow\; \pi\bigl[\delta(\omega - \omega_0) + \delta(\omega + \omega_0)\bigr]$$

$$\sin(\omega_0 t) \;\leftrightarrow\; -j\pi\bigl[\delta(\omega - \omega_0) - \delta(\omega + \omega_0)\bigr]$$

A positive-real impulse weight has phase $0$; a negative-imaginary weight ($-j$) has phase $-\pi/2$; a positive-imaginary weight ($+j$) has phase $+\pi/2$. Plotted stem heights represent the moduli $|w(\omega_k)|$ of the complex Dirac weights.

A symmetric rectangular pulse of amplitude $A$ on $[-T, T]$ (duration $2T$) has continuous-time Fourier transform:

$$X(\omega) = \int_{-T}^{T} A\,e^{-j\omega t}\,dt = \frac{2A\sin(\omega T)}{\omega} = 2AT\,\mathrm{sinc}\!\left(\frac{\omega T}{\pi}\right), \qquad X(0) = 2AT$$

where $\mathrm{sinc}(u) = \sin(\pi u)/(\pi u)$.

### Problem 1a: $x(t) = 12\cos(7t) + 8\sin(13t)$

$$12\cos(7t) \;\leftrightarrow\; 12\pi\,\delta(\omega - 7) + 12\pi\,\delta(\omega + 7)$$

$$8\sin(13t) \;\leftrightarrow\; -j8\pi\,\delta(\omega - 13) + j8\pi\,\delta(\omega + 13)$$

| $\omega$ (rad/s) | Complex Weight | Magnitude $\|w\|$ | Phase (rad) |
| ---: | --- | ---: | ---: |
| $-13$ | $+j\,8\pi$ | $8\pi = 25.1327$ | $+\pi/2$ ($+1.5708$) |
| $-7$ | $12\pi$ | $12\pi = 37.6991$ | $0$ |
| $+7$ | $12\pi$ | $12\pi = 37.6991$ | $0$ |
| $+13$ | $-j\,8\pi$ | $8\pi = 25.1327$ | $-\pi/2$ ($-1.5708$) |

![Figure 01a: 12cos(7t) + 8sin(13t)](./figures/01a_12cos7t_plus_8sin13t.png)

### Problem 1b: $x(t) = 5\sin(24t) + 15\cos(82t)$

$$5\sin(24t) \;\leftrightarrow\; -j5\pi\,\delta(\omega - 24) + j5\pi\,\delta(\omega + 24), \qquad 15\cos(82t) \;\leftrightarrow\; 15\pi\,\delta(\omega - 82) + 15\pi\,\delta(\omega + 82)$$

| $\omega$ (rad/s) | Complex Weight | Magnitude $\|w\|$ | Phase (rad) |
| ---: | --- | ---: | ---: |
| $-82$ | $15\pi$ | $15\pi = 47.1239$ | $0$ |
| $-24$ | $+j\,5\pi$ | $5\pi = 15.7080$ | $+\pi/2$ ($+1.5708$) |
| $+24$ | $-j\,5\pi$ | $5\pi = 15.7080$ | $-\pi/2$ ($-1.5708$) |
| $+82$ | $15\pi$ | $15\pi = 47.1239$ | $0$ |

![Figure 01b: 5sin(24t) + 15cos(82t)](./figures/01b_5sin24t_plus_15cos82t.png)

### Problem 1c: $x(t) = 4\sin(17t) + 3\sin(63t)$

$$4\sin(17t) \;\leftrightarrow\; -j4\pi\,\delta(\omega - 17) + j4\pi\,\delta(\omega + 17), \qquad 3\sin(63t) \;\leftrightarrow\; -j3\pi\,\delta(\omega - 63) + j3\pi\,\delta(\omega + 63)$$

| $\omega$ (rad/s) | Complex Weight | Magnitude $\|w\|$ | Phase (rad) |
| ---: | --- | ---: | ---: |
| $-63$ | $+j\,3\pi$ | $3\pi = 9.4248$ | $+\pi/2$ ($+1.5708$) |
| $-17$ | $+j\,4\pi$ | $4\pi = 12.5664$ | $+\pi/2$ ($+1.5708$) |
| $+17$ | $-j\,4\pi$ | $4\pi = 12.5664$ | $-\pi/2$ ($-1.5708$) |
| $+63$ | $-j\,3\pi$ | $3\pi = 9.4248$ | $-\pi/2$ ($-1.5708$) |

![Figure 01c: 4sin(17t) + 3sin(63t)](./figures/01c_4sin17t_plus_3sin63t.png)

### Problem 2: Rectangular Pulse of Amplitude $A = 20$ on $[-4, 4]\text{ s}$

With $A = 20$ and half-width $T = 4\text{ s}$:

$$X(\omega) = \frac{40\sin(4\omega)}{\omega} = 160\,\mathrm{sinc}\!\left(\frac{4\omega}{\pi}\right), \qquad X(0) = 160$$

$X(\omega)$ is purely real: its phase is $0$ on positive lobes, $\pi$ on negative lobes, and undefined at the zero crossings $\omega = n\pi/4$ ($n \ne 0$).

![Figure 02: Pulse A=20 on [-4, 4] s](./figures/02_pulse_A20_from_-4_to_4.png)

---

## 2. Discrete FFT, Convolution, Signals Intro & MATLAB Quiz Figures (`03`–`08`)

| Figure | Source Script(s) & Signal | Analytical / Numerical Result |
| --- | --- | --- |
| [`03_three_sinusoids_fft.png`](./figures/03_three_sinusoids_fft.png) | `fourier_of_sinusoids_v3.mlx`: $x(t) = 3\cos(2\pi\cdot 60t) + 7\sin(2\pi\cdot 120t) + 5\cos(2\pi\cdot 180t)$ at $f_s = 500\text{ Hz}$, $N = 1000$, $T = 2\text{ s}$, $X = \mathrm{fft}(x)\cdot\Delta t$. | Single-sided peaks $\|X(f)\| = 3.000$ at $60\text{ Hz}$, $7.000$ at $120\text{ Hz}$, $5.000$ at $180\text{ Hz}$. Parseval energy $E_{\text{time}} = E_{\text{freq}} = 83.000$ (matching $(3^2+7^2+5^2) = 83$). |
| [`04_rect_pulse_A3_fft_energy.png`](./figures/04_rect_pulse_A3_fft_energy.png) | `pulse_of_fourier.m` & `fourier_of_a_pulse.mlx`: Rectangular pulse $A = 3$ on $[0, 2)\text{ s}$ sampled at $f_s = 100\text{ Hz}$ for $20\text{ s}$ ($N = 2000$). | $X(0) = 6.000$. Parseval energy $E_{\text{time}} = E_{\text{freq}} = 18.000$ (`fourier_of_a_pulse.mlx` wrote `sum(abs(x).^2)*df = 90`, which is corrected in `pulse_of_fourier.m`). |
| [`05_convolution_ramp_pulse_exponential.png`](./figures/05_convolution_ramp_pulse_exponential.png) | `convolution_pulse.m` & `convolution_pulse_loop.m`: $x(t) = 4t$ on $[0, 5)$, $20$ on $[5, 10)$, else $0$; $h(t) = e^{-t}u(t)$; $\Delta t = 0.01\text{ s}$. | Exact piecewise closed form: $y(t) = 4(t - 1 + e^{-t})$ on $[0, 5]$; $y(t) = 20 - 4e^{5-t} + 4e^{-t}$ on $(5, 10]$; $y(t) = 20e^{10-t} - 4e^{5-t} + 4e^{-t}$ for $t > 10$. Exact $y(10) = 19.9732$; discrete Riemann sum peaks at $20.073$ at $t = 9.99\text{ s}$ (max error $0.100$). Loop and `conv` agree to $10^{-14}$. |
| [`06_convolution_notes_unequal_rects.png`](./figures/06_convolution_notes_unequal_rects.png) | `convolution notes.docx`: Unit rectangular pulses of width $2\text{ s}$ and width $1\text{ s}$. | Trapezoid $y(t) = t$ on $[0, 1)$, $1$ on $[1, 2)$, $3 - t$ on $[2, 3)$, and $0$ elsewhere. |
| [`07_signals_intro_steps_and_sine.png`](./figures/07_signals_intro_steps_and_sine.png) | `signals_intro_v1*.mlx` & `two_step_unit_function.mlx`: $3\sin(2\pi\cdot 20t)$, unit steps at $0.3\text{ s}$ and $0.6\text{ s}$, gated sine burst, and damped sine $3\sin(2\pi\cdot 20t)e^{-5t}$. | `two_step_unit_function(0.3, 0.6, 1)` produces a unit rectangular window on $[0.3, 0.6]\text{ s}$. |
| [`08_matlab_quiz_vector_and_matrices.png`](./figures/08_matlab_quiz_vector_and_matrices.png) | `Matlab_exercises_BME3507C_Spring_26.pdf` & `practice_for_quiz_1_2.mlx`: Quiz Problems 1–3. | Quiz 1: `count = 5`, `y = [25, 18, 20, 27, 33]` in $[14, 42]$. Quiz 2: $7\times 7$ matrix of $3\text{s}$ with $7\text{s}$ on the anti-diagonal. Quiz 3: $5\times 7$ matrix with row 1 $= 1..7$, each subsequent row $\times 3$, and columns 2 and 6 fixed at $2$ and $6$. |

### Figure 03 — Three-Tone Discrete FFT (`fourier_of_sinusoids_v3.mlx`)

![Figure 03: Three-Tone FFT](./figures/03_three_sinusoids_fft.png)

### Figure 04 — Rectangular Pulse FFT & Parseval Energy Density (`pulse_of_fourier.m`)

![Figure 04: Rectangular Pulse FFT and Energy](./figures/04_rect_pulse_A3_fft_energy.png)

### Figure 05 — Convolution of Ramp-Flat Pulse with Exponential Impulse Response (`convolution_pulse.m`)

![Figure 05: Ramp-Flat Pulse Convolved with Exponential](./figures/05_convolution_ramp_pulse_exponential.png)

### Figure 06 — Lecture Notes Convolution of Unequal Rectangular Pulses (`convolution notes.docx`)

![Figure 06: Unequal Rectangular Pulses Convolution](./figures/06_convolution_notes_unequal_rects.png)

### Figure 07 — Signals Intro: Unit Steps, Windowed Sine & Exponential Damping (`signals_intro_v1*.mlx`)

![Figure 07: Signals Intro Steps and Sine](./figures/07_signals_intro_steps_and_sine.png)

### Figure 08 — MATLAB Quiz Vector Filtering & Matrix Constructions (`Matlab_exercises_BME3507C_Spring_26.pdf`)

![Figure 08: MATLAB Quiz Vector and Matrices](./figures/08_matlab_quiz_vector_and_matrices.png)

---

## 3. Eyes-Closed Alpha & Beta EEG Analysis (`FT_Biosignals_1.mlx` & Report — Figures `09` & `09b`)

Generated by `ft_biosignals_figures.py` from `data/sophia1eyesclosed_Export_alpha_beta.txt` ($f_s = 200\text{ Hz}$, $\Delta t = 0.005\text{ s}$, $N = 1000\text{ samples}$, $T = 5.0\text{ s}$, $\Delta f = 0.2\text{ Hz}$), cross-referenced against `FT_Biosignals_1.mlx` and `Jonny_FT_Biosignals_1_Report_2746.docx`:

- **Normalized single-sided spectrum**: $X_{\text{mag}}[k] = |X[k]|/N$ where $X = \mathrm{fft}(x)$.
- **Parseval energy equations**:
  $$E_{\text{time}} = \sum_{n=0}^{N-1} |x[n]|^2 \Delta t, \qquad E_{\text{freq}} = \frac{\Delta f}{f_s^2}\sum_{k=0}^{N-1} |X[k]|^2 = \frac{1}{N f_s}\sum_{k=0}^{N-1} |X[k]|^2$$
- **Start-of-record extraction transient ($t < 0.175\text{ s}$)**: Both exported channels begin with a 26-sample flat plateau ($0\text{–}0.125\text{ s}$ at $+19.77\times 10^{-3}\text{ V}$ for Alpha and $-10.15\times 10^{-3}\text{ V}$ for Beta) that inflates the $0\text{ Hz}$ DC bin ($77.5\%$ of raw Alpha energy and $59.5\%$ of raw Beta energy lie in $<4\text{ Hz}$) and introduces $\mathrm{sinc}$ ripples across $15\text{–}50\text{ Hz}$. Trimming $t < 0.175\text{ s}$ ($N_c = 965$) reduces the $0\text{ Hz}$ DC peak by $9.0\times$ in Alpha and concentrates **68.3%** of Alpha energy in **8–13 Hz** and **77.9%** of Beta energy in **13–30 Hz**.
- **Script bugs documented in the report**:
  1. Line 24 of `FT_Biosignals_1.mlx` computes Alpha frequency energy using lowercase time-domain `x` (`sum(abs(x).^2)*df/(fs^2)`) instead of uppercase FFT `X`, dividing the true energy by $N = 1000$ (`5.5145e-08` instead of `5.5145e-05`).
  2. The Alpha spectrum plot labels the x-axis `'Time'` instead of `'Frequency (Hz)'` (with title `'frequency sepctrum of alpha'`).

| Metric | Alpha (`x = Alpha'`) | Beta (`y = Beta'`) |
| --- | --- | --- |
| **Onset plateau ($t = 0\text{–}0.125\text{ s}$, 26 pts)** | $+19.7719 \times 10^{-3}\text{ V}$ | $-10.1496 \times 10^{-3}\text{ V}$ |
| **Steady-state range ($t \ge 0.175\text{ s}$, $N_c = 965$)** | $[-2.29, +3.03] \times 10^{-3}\text{ V}$ ($\text{RMS } 0.78 \times 10^{-3}$) | $[-3.98, +3.89] \times 10^{-3}\text{ V}$ ($\text{RMS } 1.05 \times 10^{-3}$) |
| **$E_{\text{time}}$ (raw, $N = 1000$)** | `5.5145e-05` (`5.51452e-05`) | `1.9229e-05` (`1.92292e-05`) |
| **$E_{\text{freq}}$ (script output as written)** | `5.5145e-08` (`x` vs `X` typo, $\div 1000$) | `1.9229e-05` (exact Parseval match) |
| **$E_{\text{freq}}$ (corrected $\sum \|X\|^2 \Delta f / f_s^2$)** | `5.5145e-05` (exact Parseval match) | `1.9229e-05` (exact Parseval match) |
| **0 Hz DC magnitude $\|X[0]\|/N$ (raw $\to$ clean)** | $6.11 \times 10^{-4} \to 0.68 \times 10^{-4}$ ($9.0\times$ drop) | $2.50 \times 10^{-4} \to 0.36 \times 10^{-4}$ ($7.0\times$ drop; $0.4\text{ Hz}$ lobe $2.81 \times 10^{-4}$) |
| **Physiological band peak (raw $N = 1000$)** | **10.4 Hz** ($2.57 \times 10^{-4}$); 2nd at **9.4 Hz** ($2.09 \times 10^{-4}$) | **13.4 Hz** ($1.75 \times 10^{-4}$) & **18.0 Hz** ($1.64 \times 10^{-4}$) across 13–25 Hz |
| **Physiological band peak (clean $t \ge 0.175\text{ s}$)** | **10.57 Hz** ($1.96 \times 10^{-4}$) | **18.24 Hz** ($1.80 \times 10^{-4}$), cluster 13.5–20.3 Hz |
| **Band energy share (raw: $<4$ / $4\text{–}8$ / $8\text{–}13$ / $13\text{–}30$ / $>30\text{ Hz}$)** | `77.5% / 11.3% / 7.6% / 2.3% / 1.3%` | `59.5% / 7.2% / 8.1% / 22.7% / 2.6%` |
| **Band energy share (clean $t \ge 0.175\text{ s}$)** | `3.2% / 24.5% / 68.3% / 4.0% / 0.0%` | `0.2% / 0.1% / 16.9% / 77.9% / 5.0%` |

### Figure 09 — Alpha (8–13 Hz) & Beta (13–30 Hz) EEG Time & Frequency Analysis

![Figure 09: Alpha and Beta EEG Biosignals](./figures/09_alpha_beta_biosignals.png)

### Figure 09b — Steady-State Waveform Zoom, Transient Trimming & Parseval Band Breakdown

![Figure 09b: EEG Band Analysis and Transient Removal](./figures/09b_ft_biosignals_band_analysis.png)

---

## 4. Forearm Grip-Strength sEMG Fatigue & Statistical Analysis (`GripStrength.mlx`, `statistical analysis.mlx` & Report — Figures `10` & `11`)

Generated by `emg_grip_figures.py` using the lossless CSV conversions of the LabScribe grip-squeeze recordings (`data/emg_squeeze_start.csv` and `data/emg_squeeze_end.csv`, $3,006\text{ samples}$ each at $f_s = 1000\text{ Hz}$, $t \in [0, 3.005]\text{ s}$) and reconciled with both `GripStrength.mlx` (`Jonny_GripStrength_EMG_Report.docx`) and `statistical analysis.mlx`:

1. **Equivalence of the two MATLAB FFT & Parseval formulations**:
   - `GripStrength.mlx` uses normalized discrete FFT $X_{\text{mag}}[k] = |X[k]|/N$ ($\text{mV}$) and vectorized Parseval $E_{\text{freq}} = \frac{\Delta f}{f_s^2}\sum |X[k]|^2$.
   - `statistical analysis.mlx` uses continuous-time Riemann scaling $X_{\text{abs}}[k] = |\mathrm{fft}(x)|\cdot\Delta t = (N\Delta t)\,X_{\text{mag}}[k] = 2\,X_{\text{mag}}[k]$ ($\text{mV}\cdot\text{s}$) and explicit `1:N` loop Parseval $E_{\text{freq}} = \sum X_{\text{abs}}[k]^2 \Delta f$. Because $\Delta t^2 \Delta f = \Delta f / f_s^2 = \Delta t / N$, both formulations yield identical Parseval energies ($|E_{\text{time}} - E_{\text{freq}}| \le 2.8 \times 10^{-16}$).
2. **Exact match between LabScribe exports and `statistical analysis.mlx`**:
   - Each raw LabScribe file is $3.006\text{ s}$ long (`3,006` samples), which explains why the plot titles in `GripStrength.mlx` say `'First 3 seconds'` / `'last 3 seconds'` while setting $N = 2000$ ($2.0\text{ s}$).
   - Slicing `idx = 2:2002` ($N = 2000$, $2.0\text{ s}$) reproduces the exact saved numerical outputs embedded in `statistical analysis.mlx`:
     - **Start Squeeze (`fristemg`)**: $E_{\text{time}} = E_{\text{freq}} = 0.2324525 \to$ MATLAB `0.23245` $\text{mV}^2\cdot\text{s}$.
     - **End Squeeze (`lastemg`)**: $E_{\text{time}} = E_{\text{freq}} = 0.0220010 \to$ MATLAB `0.022001` $\text{mV}^2\cdot\text{s}$.
3. **Complementary biomechanical fatigue protocols**:
   - **Maximal Voluntary Contraction (MVC) squeeze (`EMG_Squeeze_*.xlsx` / `statistical analysis.mlx`)**: Channel 3 (`Muscle Force`) drops by **$-38.3\%$** ($33.80 \pm 0.61 \to 20.85 \pm 0.57$), sEMG energy drops to $0.095\times$ as high-threshold fast-twitch motor units derecruit, and the spectrum shifts downward (**$\Delta\text{MNF} = -13.96\text{ Hz}$**, **$\Delta\text{MDF} = -6.99\text{ Hz}$**).
   - **Constant-target-force grip trial (`GripStrength.mlx` & `.docx` report)**: Maintaining target grip force recruits additional motor units, increasing Parseval energy **$3.61\times$** (`0.20456` $\to$ `0.73919` $\text{mV}^2\cdot\text{s}$) while similarly compressing spectral energy toward lower frequencies ($20\text{–}80\text{ Hz}$).

### Time-Domain, Envelope, Force, Spectral & Parseval Metrics

| Metric | Start Squeeze (`2.0 s`, `N=2000`) | End Squeeze (`2.0 s`, `N=2000`) | Start Full (`3.006 s`, `N=3006`) | End Full (`3.006 s`, `N=3006`) |
| --- | ---: | ---: | ---: | ---: |
| Sampling rate $f_s$ / $\Delta f$ | `1000 Hz` / `0.500 Hz` | `1000 Hz` / `0.500 Hz` | `1000 Hz` / `0.333 Hz` | `1000 Hz` / `0.333 Hz` |
| Raw Mean $\mu$ (DC offset, mV) | `+0.000007` | `+0.000226` | `+0.000105` | `-0.000142` |
| Standard Deviation $s$ (mV) | `0.341005` | `0.104909` | `0.329954` | `0.113098` |
| Sample Variance $s^2$ ($\text{mV}^2$) | `0.116284` | `0.011006` | `0.108869` | `0.012791` |
| Overall RMS Amplitude (mV) | `0.340920` | `0.104883` (`-69.24%`) | `0.329899` | `0.113079` (`-65.72%`) |
| Rectified Mean MAV $\overline{\|x\|}$ (mV) | `0.264939 ± 0.214608` | `0.070863 ± 0.077343` | `0.254468 ± 0.209986` | `0.076917 ± 0.082904` |
| Integrated EMG $\text{IEMG} = \sum\|x\|\Delta t$ ($\text{mV}\cdot\text{s}$) | `0.529879` | `0.141727` (`-73.25%`) | `0.764930` | `0.231213` (`-69.77%`) |
| Min / Max Amplitude (mV) | `[-1.19869, +1.34249]` | `[-0.58708, +0.73563]` | `[-1.19869, +1.34249]` | `[-0.67785, +0.73563]` |
| Peak-to-Peak Amplitude (mV) | `2.54118` | `1.32270` (`-47.95%`) | `2.54118` | `1.41347` (`-44.38%`) |
| Skewness / Excess Kurtosis ($\kappa - 3$) | `+0.0742` / `+0.5275` | `+0.0549` / `+6.0175` | `+0.0851` / `+0.6627` | `-0.0365` / `+5.5647` |
| Grip Force Mean ± SD (LabScribe ch. 3) | `33.804 ± 0.608` | `20.848 ± 0.566` (`-38.33%`) | `33.015 ± 1.259` | `20.868 ± 0.483` (`-36.79%`) |
| Parseval $E_{\text{time}} = E_{\text{freq}}$ ($\text{mV}^2\cdot\text{s}$) | **`0.2324525`** (`0.23245`) | **`0.0220010`** (`0.022001`) | `0.3271525` | `0.0384376` |
| Dominant FFT Peak Frequency (Hz) | `115.00 Hz` | `134.00 Hz` | `107.45 Hz` | `134.07 Hz` |
| Peak $\|X(f)\|/N$ (`GripStrength.mlx`, mV) | `0.040495` | `0.012105` | `0.029900` | `0.012870` |
| Peak $\|X(f)\|\Delta t$ (`statistical analysis.mlx`, $\text{mV}\cdot\text{s}$) | `0.080990` | `0.024211` | `0.089880` | `0.038689` |
| **Mean Frequency MNF (Hz)** | **`165.30 Hz`** | **`151.34 Hz`** (**`-13.96 Hz` / `-8.45%`**) | **`165.49 Hz`** | **`150.00 Hz`** (**`-15.50 Hz` / `-9.37%`**) |
| **Median Frequency MDF (Hz)** | **`149.55 Hz`** | **`142.56 Hz`** (**`-6.99 Hz` / `-4.67%`**) | **`149.87 Hz`** | **`139.29 Hz`** (**`-10.59 Hz` / `-7.06%`**) |
| Band Power `<80` / `80–150` / `150–250` / `250–500 Hz` | `0.02% / 49.95% / 41.48% / 8.55%` | `0.52% / 55.56% / 39.97% / 3.95%` | `0.04% / 49.80% / 41.65% / 8.51%` | `0.29% / 60.85% / 34.27% / 4.58%` |

### Statistical Hypothesis Tests (`N = 2000`, `2.0 s` Start vs. End Squeeze)

| Hypothesis Test | Test Statistic & df | Two-Sided $p$-Value | Mean Difference & 95% CI | Effect Size / Interpretation |
| --- | --- | --- | --- | --- |
| **Welch $t$-test on raw $x(t)$ vs. $y(t)$** | $t = -0.0275$, $\text{df} = 2374.0$ | $p = 0.9781$ (NS) | $-0.00022\text{ mV}$, `[-0.0159, +0.0154]` | $d = -0.0009$ — **Zero-mean bipolar EMG trap**: raw mean test misses a $10.57\times$ power change |
| **Two-sample Variance $F$-test** | $F = 10.5656$, $\text{df}_1=\text{df}_2=1999$ | $p < 10^{-300}$ | $s_{\text{start}}^2 / s_{\text{end}}^2 = 10.57\times$ | Confirms highly significant motor-unit power reduction |
| **Welch $t$-test on rectified $\|x(t)\|$ (MAV)** | $t = 38.0474$, $\text{df} = 2509.7$ | $p = 1.74 \times 10^{-250}$ | $+0.1941\text{ mV}$, `[+0.1841, +0.2041]` | Cohen's $d = 1.203$ (large effect) |
| **Welch $t$-test on 50-ms RMS epochs ($n=40$/group)** | $t = 20.7654$, $\text{df} = 75.0$ | $p = 7.90 \times 10^{-33}$ | $+0.2420\text{ mV}$, `[+0.2188, +0.2652]` | Start `0.3362 ± 0.0571` vs. End `0.0942 ± 0.0466 mV`, Cohen's $d = 4.643$ |
| **Kolmogorov–Smirnov 2-sample test** | $D_{\text{KS}} = 0.2705$ | $p = 1.77 \times 10^{-64}$ | — | Captures scale contraction + shift from CLT Gaussian ($\kappa_{\text{ex}}=+0.53$) to leptokurtic bursts ($\kappa_{\text{ex}}=+6.02$) |
| **Welch $t$-test on Grip Force** | $t = 697.45$, $\text{df} = 3977.6$ | $p < 10^{-300}$ | $+12.956$, `[+12.919, +12.992]` | $-38.3\%$ drop in grip force across sustained MVC squeeze ($d = 22.06$) |

### Figure 10 — Grip-Strength Forearm sEMG Fatigue, Welch PSD & Parseval Verification

![Figure 10: Grip Strength sEMG Fatigue](./figures/10_grip_strength_emg_fatigue.png)

### Figure 11 — Statistical & Electromechanical Hypothesis Analysis of Forearm sEMG

![Figure 11: sEMG Statistical Analysis](./figures/11_emg_statistical_analysis.png)

---

## 5. Source Scripts & Diagnostic Notes

Parsed and cross-checked from the course MATLAB exercises and lab reports:

- `convolution notes.docx`, `convlution_timeimpulse_ex.mlx`, `convolution_pulse.m`, `convolution_pulse_loop.m`
- `fourier_of_a_pulse.asv`, `fourier_of_a_pulse.mlx`, `pulse_of_fourier.m`
- `fourier_of_sinusoids.asv`, `fourier_of_sinusoids.mlx`, `fourier_of_sinusoids_v2.mlx`, `fourier_of_sinusoids_v3.mlx`
- `FT_Biosignals_1.mlx`, `Jonny_FT_Biosignals_1_Report_2746.docx`, and `data/sophia1eyesclosed_Export_alpha_beta.txt`
- `GripStrength.mlx`, `statistical analysis.mlx`, `Jonny_GripStrength_EMG_Report.docx`, and `EMG_Squeeze_Start.xlsx` / `EMG_Squeeze_end.xlsx` (converted losslessly to `data/emg_squeeze_start.csv` and `data/emg_squeeze_end.csv`)
- `Matlab_exercises_BME3507C_Spring_26.pdf`, `Matlab_Practice_Problems.mlx`, `Matlab_Practice_Problems_1.mlx`, `practice_for_quiz_1.asv`, `practice_for_quiz_1_2.mlx`
- `signals_intro_v1.mlx`, `signals_intro_v1_sinefunction.mlx`, `signals_intro_v1_sinosuidal_complete.mlx`, `signals_intro_v1_stepfunction.mlx`, `signals_intro_v1_steppulsefunction.mlx`, `two_step_unit_function.mlx`
