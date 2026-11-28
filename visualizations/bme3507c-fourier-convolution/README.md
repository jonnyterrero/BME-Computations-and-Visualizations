# BME 3507C Fourier and convolution figures

Visualizations for the Signals and Systems (BME 3507C, Spring 2026) MATLAB exercises: the extra Fourier problems, the pulse and sinusoid scripts, convolution of a ramp-flat pulse with an exponential impulse response, the lecture-note trapezoid, the signals-intro step and sine sketches, the alpha/beta export, and the MATLAB quiz matrices.

Regenerate the PNGs with

```bash
python visualizations/bme3507c-fourier-convolution/generate_figures.py
```

The alpha/beta figure also needs the course export (not stored in this repo):

```bash
python visualizations/bme3507c-fourier-convolution/generate_figures.py \
  --biosignal /path/to/sophia1eyesclosed_Export_alpha_beta.txt
```

## Transform convention

Angular frequency ω is in rad/s. The engineering pairs used below are

```
cos(ω0 t)  <->  π [δ(ω − ω0) + δ(ω + ω0)]
sin(ω0 t)  <->  −jπ [δ(ω − ω0) − δ(ω + ω0)]
```

They follow from Euler's formulas and the pair `e^{jω0 t} <-> 2π δ(ω − ω0)`:

```
cos(ω0 t) = (e^{jω0 t} + e^{−jω0 t}) / 2
sin(ω0 t) = (e^{jω0 t} − e^{−jω0 t}) / (2j)
          = −j (e^{jω0 t} − e^{−jω0 t}) / 2
```

A positive-real weight has phase 0. A negative-imaginary weight (`−j`) has phase `−π/2`. A positive-imaginary weight (`+j`) has phase `+π/2`. Plotted magnitudes are the moduli of those complex weights. The delta functions themselves are not given a finite height.

A pulse of amplitude A on `[−T, T]` (width `2T`) has

```
X(ω) = ∫_{−T}^{T} A e^{−jωt} dt = 2 A sin(ω T) / ω
X(0) = 2 A T
     = A · 2T · sinc(ω T / π)     with sinc(u) = sin(π u) / (π u)
```

## Worked transforms

### `x(t) = 12 cos(7t) + 8 sin(13t)`

```
12 cos(7t) = 6 e^{j7t} + 6 e^{−j7t}
           <-> 12π δ(ω − 7) + 12π δ(ω + 7)

8 sin(13t) = −j4 e^{j13t} + j4 e^{−j13t}
           <-> −j 8π δ(ω − 13) + j 8π δ(ω + 13)
```

| ω (rad/s) | weight | magnitude | phase (rad) |
| ---: | --- | ---: | ---: |
| −13 | `+j 8π` | `8π` = 25.1327 | `+π/2` |
| −7 | `12π` | `12π` = 37.6991 | 0 |
| +7 | `12π` | `12π` = 37.6991 | 0 |
| +13 | `−j 8π` | `8π` = 25.1327 | `−π/2` |

Figure: `figures/01a_12cos7t_plus_8sin13t.png`

### `x(t) = 5 sin(24t) + 15 cos(82t)`

```
5 sin(24t)  <-> −j 5π δ(ω − 24) + j 5π δ(ω + 24)
15 cos(82t) <-> 15π δ(ω − 82) + 15π δ(ω + 82)
```

| ω (rad/s) | weight | magnitude | phase (rad) |
| ---: | --- | ---: | ---: |
| −82 | `15π` | `15π` = 47.1239 | 0 |
| −24 | `+j 5π` | `5π` = 15.7080 | `+π/2` |
| +24 | `−j 5π` | `5π` = 15.7080 | `−π/2` |
| +82 | `15π` | `15π` = 47.1239 | 0 |

Figure: `figures/01b_5sin24t_plus_15cos82t.png`

### `x(t) = 4 sin(17t) + 3 sin(63t)`

```
4 sin(17t) <-> −j 4π δ(ω − 17) + j 4π δ(ω + 17)
3 sin(63t) <-> −j 3π δ(ω − 63) + j 3π δ(ω + 63)
```

| ω (rad/s) | weight | magnitude | phase (rad) |
| ---: | --- | ---: | ---: |
| −63 | `+j 3π` | `3π` = 9.4248 | `+π/2` |
| −17 | `+j 4π` | `4π` = 12.5664 | `+π/2` |
| +17 | `−j 4π` | `4π` = 12.5664 | `−π/2` |
| +63 | `−j 3π` | `3π` = 9.4248 | `−π/2` |

Figure: `figures/01c_4sin17t_plus_3sin63t.png`

### Pulse of amplitude 20 from −4 s to +4 s

`A = 20`, `T = 4`, so

```
X(ω) = 40 sin(4ω) / ω = 160 sinc(4ω / π)
X(0) = 160
```

`X(ω)` is real. Its phase is 0 on positive lobes and π on negative lobes, and it is undefined at the zeros `ω = nπ/4`, `n ≠ 0`.

Figure: `figures/02_pulse_A20_from_-4_to_4.png`

## Other figures

| Figure | Signal | Closed form or numerical result |
| --- | --- | --- |
| `figures/03_three_sinusoids_fft.png` | `x(t) = 3 cos(2π·60 t) + 7 sin(2π·120 t) + 5 cos(2π·180 t)` from `fourier_of_sinusoids_v3.mlx`. Spectrum uses `X = fft(x)·dt`, `fs = 500 Hz`, `N = 1000`, duration 2 s. | Finite-record peaks `\|X\|` = 3.000 at 60 Hz, 7.000 at 120 Hz, 5.000 at 180 Hz. Energy `E_time = E_freq = 83.000` (analytical target `(9+49+25) = 83`). |
| `figures/04_rect_pulse_A3_fft_energy.png` | Amplitude 3 on `[0, 2)` s, sampled at 100 Hz for 20 s (`pulse_of_fourier.m`, and the same pulse in `fourier_of_a_pulse.mlx` / `fourier_of_sinusoids_v2.mlx`). | `X(0) = 6`. Parseval energy `E_time = E_freq = 18`. |
| `figures/05_convolution_ramp_pulse_exponential.png` | `x(t) = 4t` on `[0, 5)`, `20` on `[5, 10)`, else 0. `h(t) = e^{−t} u(t)`. `dt = 0.01` as in `convolution_pulse.m` and `convolution_pulse_loop.m`. | Closed form: `y = 4(t − 1 + e^{−t})` on `[0, 5]`; `y = 20 − 4e^{5−t} + 4e^{−t}` on `(5, 10]`; `y = 20e^{10−t} − 4e^{5−t} + 4e^{−t}` for `t > 10`. `y(10) = 19.9732`. The script's sum peaks at 20.073 at `t = 9.99` s (Riemann-sum error, max absolute difference 0.100). The loop and `conv` agree to `1e−14`. |
| `figures/06_convolution_notes_unequal_rects.png` | Unit pulses, width 2 and width 1, from the convolution notes. | `y(t) = t` on `[0, 1)`, `1` on `[1, 2)`, `3 − t` on `[2, 3)`, else 0. |
| `figures/07_signals_intro_steps_and_sine.png` | `3 sin(2π·20 t)`; steps at 0.3 s and 0.6 s; their difference; that pulse times the sine; the sine times `e^{−5t}`; `two_step_unit_function(0.3, 0.6, 1)`. | The two-step pulse is `1` on `[0.3, 0.6]` and 0 elsewhere. |
| `figures/08_matlab_quiz_vector_and_matrices.png` | Quiz vector and the two matrices from `Matlab_exercises_BME3507C_Spring_26.pdf`. | `count = 5`, `y = 25  18  20  27  33`. Anti-diagonal of 7s in a 7×7 matrix of 3s. The 5×7 matrix matches the PDF example (first row is the column index, each later free entry is 3 times the one above, columns 2 and 6 stay at 2 and 6). |
| `figures/09_alpha_beta_biosignals.png` | Alpha and Beta columns of `sophia1eyesclosed_Export_alpha_beta.txt`, `N = 1000`, `fs = 200 Hz`, as in `FT_Biosignals_1.mlx`. | Time energies equal the corrected frequency energies: alpha `5.5145e−5`, beta `1.9229e−5`. Largest bin below 50 Hz is 0.60 Hz for both (onset step in the export). Inside the named bands the peaks are 10.4 Hz (`2.57e−4`) for alpha and 13.4 Hz (`1.75e−4`) for beta, in the script's `\|FFT\|/N` scaling. |

## Source files

All of the named course files were found in OneDrive under `School/signals and systems/Matlab Exercises` (a second copy sits under `Programming Projects/Heartwire/5amClub/learning/coursework/Biomedical_Engineering/Signals_and_Systems/Matlab Exercises`). They were not in this git repository. The original PDF, docx, and live scripts are not committed here.

Parsed and used:

- `convolution notes.docx`
- `convlution_timeimpulse_ex.mlx` (spelling as stored)
- `convolution_pulse.m`, `convolution_pulse_loop.m`
- `fourier_of_a_pulse.asv`, `fourier_of_a_pulse.mlx`
- `fourier_of_sinusoids.asv`, `fourier_of_sinusoids.mlx`, `fourier_of_sinusoids_v2.mlx`, `fourier_of_sinusoids_v3.mlx`
- `FT_Biosignals_1.mlx` together with `sophia1eyesclosed_Export_alpha_beta.txt`
- `Matlab_exercises_BME3507C_Spring_26.pdf` (the `(1)` copy and the truncated `Matlab_exercises_BM....E3507C_Spring_26.pdf` are the same 93,737-byte file)
- `Matlab_Practice_Problems.mlx`, `Matlab_Practice_Problems_1.mlx`
- `practice_for_quiz_1.asv`, `practice_for_quiz_1_2.mlx`
- `pulse_of_fourier.m`
- `signals_intro_v1.mlx`, `signals_intro_v1_sinefunction.mlx`, `signals_intro_v1_sinosuidal_complete.mlx`, `signals_intro_v1_stepfunction.mlx`, `signals_intro_v1_steppulsefunction.mlx`
- `two_step_unit_function.mlx`
- the attached extra Fourier problems (same image as `signals and systems test 4 practice problems.png`)

Not plotted, and why:

- `GripStrength.mlx` reads workspace arrays `firstemg` and `lastemg`. No EMG file with those names is in the MATLAB folder or elsewhere on the drive that was searched. No synthetic EMG was substituted.
- `statistical analysis.mlx` reads `fristemg` and `lastemg`. Same missing arrays.

Notes from the scripts that change the figures:

- `convlution_timeimpulse_ex.mlx` writes `S = s + ...` and then stores `y(k) = s`, so the plotted convolution stays zero. The figure uses the corrected sum in `convolution_pulse.m` / `convolution_pulse_loop.m`.
- `fourier_of_a_pulse.mlx` computes a "frequency energy" as `sum(|x|^2)·df`, which equals 90 for this pulse, not the Parseval value 18. `pulse_of_fourier.m` uses `sum(|X|^2)·df` and matches 18. The figure follows that.
- `fourier_of_sinusoids.asv` stops at an unfinished line (`3cos` without a multiplication operator). `fourier_of_sinusoids.mlx` and `fourier_of_sinusoids_v2.mlx` are the rectangular-pulse FFT, not the three-tone signal. The three-tone spectrum is `fourier_of_sinusoids_v3.mlx`.
- The alpha frequency-energy line in `FT_Biosignals_1.mlx` sums `|x|^2` instead of `|X|^2`, which prints `5.515e−8` instead of `5.515e−5`. The beta cell uses `Y` and matches the time energy. The figure reports the matching pair.
- `two_step_unit_function.mlx` assigns `t0 = 0.3` and `t1 = 0.6` before the argument checks, so those inputs are overridden. The figure is that pulse.
- Several pulse scripts call `zeros(N)`, which in MATLAB is an `N×N` matrix. The loops and axis limits describe a length-`N` vector, and that is what is plotted.
