# PROJECT_STATE: Passive RF Backscatter Tag System

## 1. Current Status

In this session, we consolidated, sanitized, verified, and published the complete **Single-Sided FR-4 Passive RF Backscatter Tag System** open-source research platform:
- **GitHub Repository Published:** Live public repository at [github.com/hjafari890/passive-rf-backscatter-tag](https://github.com/hjafari890/passive-rf-backscatter-tag) under account `hjafari890` with release tag [`v1.0.0`](https://github.com/hjafari890/passive-rf-backscatter-tag/releases/tag/v1.0.0).
- **Repository Structure Standardized:** Curated clean directories for `hardware/` (KiCad 9.0 projects, CAM Gerbers, DXFs), `software/` (USRP Python GUI and GNU Radio flowgraphs), `simulation/` (electrodynamic solvers and link budgets), `docs/assets/` (photos, micrographs, and GUI captures extracted from the slide deck), and `tests/` (automated verification suite).
- **Security & Hygiene Enforced:** Excluded all large binaries (`SDR-Radio-V3.4-Setup.exe` [98 MB], 44 MB PPTX, research PDFs), raw `.mat` IQ snapshot archives, cloned third-party repos (`open source systems/`), and absolute local machine paths via comprehensive `.gitignore`.
- **Automated Verification:** 27/27 unit and integration tests passing covering KiCad DRC/zero-via constraints, Harrington simulation models, CPWG solvers, SDR mock streaming, and markdown asset link integrity.

---

## 2. Key Parameters & Specifications

### 2.1 Substrate & Fabrication Profile (CNC Milling Constraint)
- **Material:** Standard single-sided FR-4 laminate.
- **Dielectric Properties:** Relative permittivity $\varepsilon_r = 4.40$, loss tangent $\tan\delta = 0.020$, dielectric height $h = 1.60\,\text{mm}$.
- **Metallization:** 1 oz top copper foil ($t = 35\,\mu\text{m}$), single-sided (`F.Cu`), **strictly zero vias / zero through-hole plating**.
- **Milling Geometry:** $0.40\,\text{mm}$ isolation routing tool, $\ge 0.50\,\text{mm}$ safety clearance, $\ge 0.50\,\text{mm}$ minimum trace width.

### 2.2 RF Feedline Dimensions (Coplanar Waveguide with Ground - CPWG)
- **Trace Width ($W$):** $1.85\,\text{mm}$
- **Ground Clearance Gap ($G$):** $0.50\,\text{mm}$
- **Characteristic Impedance ($Z_0$):** $49.01\,\Omega \approx 50.0\,\Omega$ matched to SDR frontend.
- **Conformal Mapping Model:**
  $$k = \frac{W}{W + 2G} = \frac{1.85}{2.85} \approx 0.6491, \quad k' = \sqrt{1 - k^2}$$
  $$\varepsilon_{\text{eff}} = 1 + \frac{\varepsilon_r - 1}{2} \frac{K(k')K(k_1)}{K(k)K(k_1')}$$

### 2.3 Fabricated Tag Prototype Geometries

| Parameter | Board 1: 2.44 GHz IFA Tag | Board 2: Sub-1GHz Meander Monopole | Board 3: Leggiero Cavity Bowtie Tag |
| :--- | :--- | :--- | :--- |
| **Center Frequency ($f_0$)** | $2.440\,\text{GHz}$ (ISM / Wi-Fi) | $868 / 915\,\text{MHz}$ (EU/US Sub-1GHz) | $2.437\,\text{GHz}$ (Wi-Fi Ch 6) |
| **Antenna Topology** | Planar Inverted-F (TI SWRA117D deriv.) | Quarter-wave inductive meander | Two $80^\circ$ radial sector bowties |
| **Physical Radiator Size** | $15.2 \times 5.7\,\text{mm}$ trace radiator | $L_{\text{eff}} = 73.5\,\text{mm}$ meandering | Sector radius $R = 10.16\,\text{mm}$ |
| **Substrate Dimensions** | $45.0 \times 35.0 \times 1.6\,\text{mm}$ | $38.0 \times 32.0 \times 1.6\,\text{mm}$ | $45.0 \times 30.0 \times 1.6\,\text{mm}$ |
| **Cavity / Ground Shield** | Top-layer ground plane border | Top-layer ground counterpoise | $36.0 \times 15.5\,\text{mm}$ perimeter cavity |
| **Simulated Return Loss** | $S_{11} = -21.4\,\text{dB}$ at $2.44\,\text{GHz}$ | $S_{11} = -18.7\,\text{dB}$ at $868\,\text{MHz}$ | $S_{11} = -22.3\,\text{dB}$ at $2.437\,\text{GHz}$ |
| **Antenna Gain ($G_a$)** | $+2.1\,\text{dBi}$ | $+1.4\,\text{dBi}$ | $+2.4\,\text{dBi}$ |

### 2.4 Harrington Loaded-Scatterer Backscatter Formulation
- **Scattering Field Formulation:**
  $$\sigma(Z_L) = \left| \sqrt{\sigma_{\text{str}}} - \frac{\lambda}{\sqrt{4\pi}} \frac{R_a}{Z_a + Z_L} \cdot \tilde{g} \right|^2$$
- **Differential Radar Cross Section ($\Delta\sigma$):**
  $$\Delta\sigma = \frac{\lambda^2}{4\pi} G_a^2 |\Delta\Gamma|^2$$
- **3-Pin Header (`J1`) Modulation States:**
  - **State 1 ($50\,\Omega$ SMD 0805):** $Z_L = 50\,\Omega \implies \Gamma \approx 0$ (Absorb; minimum reflection, constellation center).
  - **State 2 (Short to GND):** $Z_L = 0\,\Omega \implies \Gamma \approx -1 \angle 180^\circ$ (Reflect with $180^\circ$ phase inversion).
  - **State 3 (Open Circuit):** $Z_L = \infty\,\Omega \implies \Gamma \approx +1 \angle 0^\circ$ (Reflect in-phase).
- **Calculated Contrast:**
  - Absorb vs. Reflect ($|\Delta\Gamma| \approx 1.0$): $\Delta\sigma \approx -22.5\,\text{dBsm}$, yielding $+3.5$ to $+5.2\,\text{dB}$ received power step at $1.0\,\text{m}$ bistatic distance.
  - Short vs. Open ($|\Delta\Gamma| = 2.0$): $180^\circ$ phase flip across the constellation plane.

---

## 3. Decisions & Trade-offs

1. **Manual 3-Pin Jumper vs. Active RF Switch / MCU:**
   - *Decision:* Chose an entirely passive 3-pin manual jumper header (`J1`) for the proof-of-concept.
   - *Rationale:* Allowed immediate physical validation of the electromagnetic scattering theorem with zero DC power consumption, zero battery, and zero circuit board complexity.
   - *Trade-off:* The tag modulates directly at carrier frequency $f_c$ with no subcarrier frequency shift ($\Delta f = 0$). The backscatter signal appears as a tiny millivolt DC step on top of massive Line-of-Sight (LoS) carrier leakage and stationary multipath clutter. Manual jumper switching also introduces body capacitance hand-proximity artifacts.
2. **Single-Sided Zero-Via Topologies vs. Multi-layer Microstrip:**
   - *Decision:* Strictly constrained all boards to single-sided copper (`F.Cu`) with coplanar waveguide with ground (CPWG) routing and zero vias.
   - *Rationale:* Enabled rapid, instant in-house CNC isolation milling on single-sided copper stock without chemical through-hole via plating.
   - *Trade-off:* Requires dedicated coplanar ground clearances and wider traces ($1.85\,\text{mm}$ trace with $0.50\,\text{mm}$ gap) compared to multi-layer microstrip.
3. **GNU Radio C++ DSP vs. Pure Python GUI:**
   - *Decision:* Supported both a custom Python Tkinter GUI and a GNU Radio Companion flowgraph.
   - *Rationale:* Python GUI provides user-friendly logging, MATLAB `.mat` export, and auto-zero baseline cancellation; GNU Radio's compiled C++ DSP and hardware-accelerated Qt vector sink eliminate Python GIL latency and allow immediate visual observation of subtle IQ phase shifts.
4. **Repository Sanitization & Artifact Isolation:**
   - *Decision:* Excluded external cloned repos (`open source systems/`), massive PPTX/PDF files, and binary installers from git tracking while extracting and committing only high-resolution PNG assets into `docs/assets/`.
   - *Rationale:* Avoided repository bloat (>150 MB reduced to lean, lightweight git history) and eliminated security/privacy leakage.

---

## 4. Open Issues & Next Steps

1. **Active RF Switching & Frequency-Shifting Subcarrier (P0):**
   - Replace the manual jumper with an ultra-low-power MCU (e.g., MSP430, ATTiny) controlling an RF switch (ADG902, ADG919, PIN diode, or fast RF MOSFET) toggling at $\Delta f = 100\,\text{kHz} \dots 1\,\text{MHz}$.
   - *Benefit:* Shifts the backscatter modulation into sidebands ($f_c \pm \Delta f$), completely avoiding DC carrier leakage and 1/f flicker noise.
2. **Board 2 (Sub-1GHz) Hardware Test Setup (P1):**
   - Acquire and connect an 868/915 MHz antenna (e.g., Sub-1GHz dipole/monopole) to the USRP-2900, as the current VERT2450 dual-band antenna reflects $>90\%$ of RF power at 900 MHz.
3. **Automated Demodulation & Packet Decoding Pipeline (P1):**
   - Implement automated binary ASK/BPSK slicing, preamble detection, and bit-error rate (BER) calculation in the GNU Radio flowgraph and Python backend.
4. **Calibrated Bistatic Range & Radar Cross Section Measurements (P2):**
   - Conduct systematic step-response distance measurements ($0.5\,\text{m}$ to $5.0\,\text{m}$) in a controlled environment to validate measured differential power steps against theoretical Harrington radar cross section calculations.
