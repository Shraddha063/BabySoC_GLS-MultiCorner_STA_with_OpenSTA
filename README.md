# BabySoC GLS and Multi-Corner STA Using OpenSTA

**Assignment:** Gate-Level Simulation (GLS) and Multi-Corner Static Timing Analysis  
**Design:** VSDBabySoC  
**Tools:** Yosys · Icarus Verilog · GTKWave · OpenSTA  
**PDK:** Sky130 HD  
**Focus PVT corner:** `ff_n40C_1v65`

---

## 1. Project overview

This assignment covers post-synthesis gate-level simulation of VSDBabySoC and static timing analysis across 13 process, voltage and temperature (PVT) corners.

The work documented here includes:

- Synthesis and post-synthesis gate-level simulation.
- RTL and GLS checkpoint observation and comparison.
- Reference and custom timing-constraint analysis.
- Setup and hold WNS comparison across 13 PVT corners.
- Critical-path observations and frequency estimates.
- Graphs generated from the included corner-summary CSV.

This repository is a compact assignment-results package. It does not include the upstream BabySoC source tree, third-party libraries or a copied netlist. The screenshots below are the original evidence images uploaded for this assignment; the timing graphs are generated result images included in this repository.

## 2. Configuration

| Parameter | Value |
|---|---:|
| Reference clock period | 10.00 ns |
| Custom clock period | 8.50 ns |
| Setup uncertainty | 0.30 ns |
| Hold uncertainty | 0.08 ns |
| Focus PVT corner | `ff_n40C_1v65` |
| GLS checkpoint | 22.43 µs |
| PVT corners analysed | 13 |

## 3. Gate-level simulation

The RTL and post-synthesis GLS observations were compared at the assigned checkpoint. At the recorded checkpoint observation, the following signal values matched:

| Signal | RTL | Post-synthesis GLS |
|---|---|---|
| `RV_TO_DAC` | `1100110100` | `1100110100` |
| `OUT_real` | `1` | `1` |
| `OUT_logic` | `1` | `1` |

This is a comparison of the recorded signal values at the selected checkpoint, not exhaustive formal equivalence.

### 3.1 RTL / pre-synthesis simulation waveform

![Original pre-synthesis RTL GTKWave screenshot](screenshots/Screenshot%202026-12-14%20121950%281%29.webp)

*Figure 1. Original GTKWave screenshot of the pre-synthesis RTL simulation (`Screenshot 2026-12-14 121950(1).webp`).*

### 3.2 Post-synthesis gate-level simulation waveform

![Original post-synthesis GLS GTKWave screenshot](screenshots/Screenshot%202026-12-14%20123723%281%29.webp)

*Figure 2. Original GTKWave screenshot of the post-synthesis gate-level simulation (`Screenshot 2026-12-14 123723(1).webp`).*

### 3.3 RTL checkpoint waveform observation

![Original RTL checkpoint GTKWave screenshot](screenshots/Screenshot%202026-12-14%20130112%281%29.webp)

*Figure 3. Original RTL waveform screenshot showing the checkpoint observation (`Screenshot 2026-12-14 130112(1).webp`).*

### 3.4 Yosys synthesis

The VSDBabySoC design was synthesized using Yosys with the Sky130 HD typical-corner Liberty library.

The synthesis script used for the design is `src/script/yosys.ys`.

Run the synthesis script from the BabySoC project root:

```bash
cd ~/VSDBabySoC
yosys -s src/script/yosys.ys
```

The synthesis flow reads the RTL and required technology libraries, performs synthesis and generates the gate-level netlist used for post-synthesis simulation.

**Note:** The complete original synthesis environment, RTL source files, technology libraries and generated netlist are not included in this results-only repository.

### 3.5 Post-synthesis GLS compilation and simulation

Icarus Verilog was used to compile and run the post-synthesis simulation.

The functional gate-level simulation was compiled using:

```bash
iverilog -g2012 -DFUNCTIONAL -DPOST_SYNTH_SIM \
-o post_synth_sim.out \
src/module/testbench.v
```

Run the compiled simulation:

```bash
vvp post_synth_sim.out
```

The resulting waveform was inspected using GTKWave:

```bash
gtkwave post_synth_sim.vcd
```

`-DFUNCTIONAL` selects functional cell models. This simulation is not a timing-annotated SDF simulation.

### 3.6 VCD checkpoint extraction

The assigned GLS checkpoint was 22.43 µs.

The VCD checkpoint extraction script was used to inspect the signal values at the target timestamp.

The target time in a VCD file with 1 ps timescale is:

```python
target_time = 22_430_000
```

The expected signal observations at the checkpoint were:

```text
RV_TO_DAC = 1100110100
OUT_real  = 1
OUT_logic = 1
```

The same signal values were observed in the pre-synthesis and post-synthesis simulation at the selected checkpoint.

To inspect the waveform manually:

```bash
gtkwave output/pre_synth_sim/pre_synth_sim.vcd
```

The checkpoint comparison is a selected-time functional observation, not a claim of exhaustive equivalence.

## 4. Multi-corner static timing analysis

OpenSTA was used to evaluate setup and hold timing under two constraint configurations:

- **Reference:** 10.00 ns clock period.
- **Custom:** 8.50 ns clock period, 0.30 ns setup uncertainty and 0.08 ns hold uncertainty.

The analysis covers the following 13 PVT corners:

- **FF:** `ff_100C_1v65`, `ff_100C_1v95`, `ff_n40C_1v56`, `ff_n40C_1v65`, `ff_n40C_1v76`
- **SS:** `ss_100C_1v40`, `ss_100C_1v60`, `ss_n40C_1v28`, `ss_n40C_1v35`, `ss_n40C_1v40`, `ss_n40C_1v44`, `ss_n40C_1v76`
- **TT:** `tt_025C_1v80`

### 4.1 Reference SDC constraints

The reference timing configuration uses a 10 ns clock period.

The corresponding constraint file is `constraints/reference.sdc`.

```tcl
create_clock -name clk -period 10.00 [get_pins */CLK]
```

### 4.2 Custom SDC constraints

The custom timing configuration uses an 8.50 ns clock period, 0.30 ns setup uncertainty and 0.08 ns hold uncertainty.

The corresponding constraint file is `constraints/custom.sdc`.

```tcl
set ff_clk_pins [get_pins */CLK]

create_clock -name clk -period 8.50 $ff_clk_pins

set_clock_uncertainty -setup 0.30 [get_clocks clk]
set_clock_uncertainty -hold 0.08 [get_clocks clk]
```

### 4.3 Multi-corner OpenSTA analysis

The timing analysis was performed for all 13 PVT corners under both reference and custom constraints.

The general OpenSTA command sequence for loading the design and performing timing analysis is:

```tcl
read_liberty <corner_liberty_file>
read_verilog <synthesized_netlist>
link_design vsdbabysoc

read_sdc <constraint_file>

report_checks -path_delay max
report_checks -path_delay min

report_worst_slack -max
report_worst_slack -min
```

The library and netlist paths must correspond to the synthesis and PVT-corner environment used for the original run.

The reference and custom constraint runs were performed separately for each corner. Their recorded results are summarized in `results/corner_summary.csv`.

**Important clock-model detail:** The top-level `vsdbabysoc` design does not expose the PLL-generated `CLK` as a top-level input port. In the recorded OpenSTA setup, the PLL output clock did not propagate to the sequential clock pins. The working register-to-register timing setup therefore created clocks directly on the flip-flop clock pins, as shown in the custom constraint snippet above.

### 4.4 Focus-corner results — `ff_n40C_1v65`

| Metric | Reference | Custom |
|---|---:|---:|
| Setup WNS | +2.32 ns | +0.52 ns |
| Hold WNS | +0.26 ns | +0.18 ns |

The focus corner retains positive setup and hold slack under the custom constraints.

### 4.5 Multi-corner WNS results

All values are in nanoseconds. Negative setup WNS indicates a setup violation.

| PVT corner | Reference setup | Reference hold | Custom setup | Custom hold |
|---|---:|---:|---:|---:|
| `ff_100C_1v65` | +3.51 | +0.25 | +1.71 | +0.17 |
| `ff_100C_1v95` | +4.51 | +0.20 | +2.71 | +0.12 |
| `ff_n40C_1v56` | +1.14 | +0.30 | -0.66 | +0.22 |
| `ff_n40C_1v65` | +2.32 | +0.26 | +0.52 | +0.18 |
| `ff_n40C_1v76` | +3.50 | +0.23 | +1.70 | +0.15 |
| `ss_100C_1v40` | -14.07 | +0.91 | -15.87 | +0.83 |
| `ss_100C_1v60` | -6.21 | +0.65 | -8.01 | +0.57 |
| `ss_n40C_1v28` | -52.82 | +1.84 | -54.62 | +1.76 |
| `ss_n40C_1v35` | -33.30 | +1.36 | -35.10 | +1.28 |
| `ss_n40C_1v40` | -25.02 | +1.13 | -26.82 | +1.05 |
| `ss_n40C_1v44` | -20.46 | +1.00 | -22.26 | +0.92 |
| `ss_n40C_1v76` | -4.60 | +0.51 | -6.40 | +0.43 |
| `tt_025C_1v80` | +1.45 | +0.32 | -0.35 | +0.24 |

All recorded custom hold WNS values are positive. The worst custom setup WNS is -54.62 ns at `ss_n40C_1v28`; the smallest custom hold margin is +0.12 ns at `ff_100C_1v95`.

## 5. Timing graphs

The six PNG graphs below are included in the `graphs/` directory and embedded here using repository-relative image links. They are generated from `results/corner_summary.csv` by `scripts/generate_graphs.py`.

### 5.1 Setup WNS — reference constraints

![Reference setup WNS across 13 PVT corners](graphs/setup_reference.png)

*Figure 4. Reference setup WNS across the 13 PVT corners.*

### 5.2 Setup WNS — custom constraints

![Custom setup WNS across 13 PVT corners](graphs/setup_custom.png)

*Figure 5. Custom setup WNS across the 13 PVT corners.*

### 5.3 Reference versus custom setup WNS

![Reference versus custom setup WNS comparison](graphs/setup_comparison.png)

*Figure 6. Reference and custom setup WNS comparison.*

### 5.4 Hold WNS — reference constraints

![Reference hold WNS across 13 PVT corners](graphs/hold_reference.png)

*Figure 7. Reference hold WNS across the 13 PVT corners.*

### 5.5 Hold WNS — custom constraints

![Custom hold WNS across 13 PVT corners](graphs/hold_custom.png)

*Figure 8. Custom hold WNS across the 13 PVT corners.*

### 5.6 Reference versus custom hold WNS

![Reference versus custom hold WNS comparison](graphs/hold_comparison.png)

*Figure 9. Reference and custom hold WNS comparison.*

### 5.7 Graph observations

- The custom 8.50 ns clock constraint reduces setup slack compared with the 10.00 ns reference constraint.
- The focus corner `ff_n40C_1v65` retains +0.52 ns custom setup slack.
- Custom setup violations occur at `ff_n40C_1v56`, the TT corner and all listed SS corners.
- All recorded custom hold WNS values remain positive.

## 6. Critical-path observations

### 6.1 Focus-corner setup path — `ff_n40C_1v65`

| Parameter | Recorded value |
|---|---:|
| Startpoint | `_10218_` |
| Endpoint | `_9527_` |
| Arrival time | 7.53 ns |
| Required time | 8.05 ns |
| Slack | +0.52 ns |
| Notable logic | Inverter, NOR, NAND and AOI cells |
| Notable net fanout | 132 |

### 6.2 Worst setup path — `ss_n40C_1v28`

| Parameter | Recorded value |
|---|---:|
| Startpoint | `_10249_` |
| Endpoint | `_9249_` |
| Arrival time | 62.23 ns |
| Required time | 7.61 ns |
| Slack | -54.62 ns |
| High-delay cell `_5120_` | 20.12 ns |
| High-delay cell `_5164_` | 11.72 ns |
| Notable net fanout | 63 |

### 6.3 Worst hold path — `ss_n40C_1v28`

| Parameter | Recorded value |
|---|---:|
| Startpoint | `_10370_` |
| Endpoint | `_10106_` |
| Arrival time | 1.46 ns |
| Required time | -0.30 ns |
| Slack | +1.76 ns |

## 7. Frequency estimates

### Focus corner — `ff_n40C_1v65`

Using the recorded path arrival time:

\[
T_{min}=7.53+0.15+0.30=7.98\text{ ns}
\]

\[
F_{max}=\frac{1}{7.98\text{ ns}}\approx125.31\text{ MHz}
\]

### Typical corner — `tt_025C_1v80`

Using the custom setup result:

\[
T_{min}=8.50+0.35=8.85\text{ ns}
\]

\[
F_{max}=\frac{1}{8.85\text{ ns}}\approx112.99\text{ MHz}
\]

These are estimates under the timing model used; they are not post-clock-tree or extracted-parasitic frequency measurements.

## 8. OpenSTA terminal evidence

![Original OpenSTA terminal and report-count screenshot](screenshots/Screenshot%202026-12-15%20101046.webp)

*Figure 10. Original terminal screenshot showing the OpenSTA timing output, summary CSV, critical-path evidence, graph files and report counts (`Screenshot 2026-12-15 101046.webp`).*

## 9. Hand-drawn work — reserved for upload

The following spaces are intentionally reserved for the original hand-drawn assignment evidence. No placeholder image has been fabricated. Upload each actual image into `screenshots/` and then replace the corresponding instruction with an image embed.

### 9.1 Hand-drawn design / simulation flow

**Reserved:** upload the original design-flow drawing as `screenshots/hand_drawn_design_flow.png`, then embed it here.

### 9.2 Hand-drawn timing analysis

**Reserved:** upload the original timing-analysis drawing as `screenshots/hand_drawn_timing_analysis.png`, then embed it here.

### 9.3 Additional handwritten calculations / observations

**Reserved:** upload the original handwritten notes as `screenshots/hand_drawn_notes.png`, then embed them here.

## 10. Additional STA report screenshots — reserved for upload

The original terminal evidence uploaded for this project is embedded in Section 8. If separate screenshots of the detailed reports are required, add the actual images here; these are reserved slots, not claims that such screenshots are already present.

- **Focus-corner setup report:** add `screenshots/focus_corner_setup.png`.
- **Worst-corner setup report:** add `screenshots/worst_corner_setup.png`.
- **Hold timing report:** add `screenshots/hold_timing_report.png`.

## 11. Timing-model limitation

In the recorded OpenSTA setup, the PLL output clock did not propagate to the sequential clock pins. Register-to-register timing was therefore obtained by creating clocks directly on the flip-flop clock pins.

Consequently, these results do not model PLL clock propagation, clock-tree insertion delay, clock skew or extracted interconnect parasitics. Timing and Fmax conclusions must be interpreted within this idealized clock model, not as post-route sign-off results.

## 12. Repository contents

```text
BabySoC_GLS-MultiCorner_STA_with_OpenSTA/
├── README.md
├── results/
│   └── corner_summary.csv
├── constraints/
│   ├── reference.sdc
│   └── custom.sdc
├── scripts/
│   └── generate_graphs.py
├── graphs/
│   ├── setup_reference.png
│   ├── setup_custom.png
│   ├── setup_comparison.png
│   ├── hold_reference.png
│   ├── hold_custom.png
│   └── hold_comparison.png
└── screenshots/
    ├── Screenshot 2026-12-14 121950(1).webp
    ├── Screenshot 2026-12-14 123723(1).webp
    ├── Screenshot 2026-12-14 130112(1).webp
    └── Screenshot 2026-12-15 101046.webp
```

The hand-drawn and additional STA evidence files listed in Sections 9 and 10 are not included yet; those slots are reserved for later upload.

## 13. Regenerating the graphs

Run from the repository root:

```bash
python3 scripts/generate_graphs.py
```

Requirements: Python 3 and Matplotlib.

The script reads `results/corner_summary.csv` and generates the six timing graphs in the `graphs/` directory.

## 14. Prediction vs. Result — Final Conclusion

The initial timing predictions were based on the expected behaviour of the selected clock period and PVT corners. The actual STA results showed that the custom 8.50 ns constraint passed at the focus corner (`ff_n40C_1v65`), with +0.52 ns setup slack, but failed at several other corners, particularly the slow corners. The difference arises because actual path delays depend on cell propagation delays, logic depth, fanout, and process-voltage-temperature variations, which cannot be fully predicted from the clock period alone. The hold checks remained positive across all 13 corners. Thus, the results demonstrate why multi-corner STA is necessary to validate timing predictions across operating conditions.
