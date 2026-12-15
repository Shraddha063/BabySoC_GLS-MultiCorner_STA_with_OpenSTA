# BabySoC GLS and Multi-Corner STA — Assignment Results

This is a compact, newly authored results package. It contains no upstream
BabySoC source tree, copied README, third-party library files, or copied
netlist. The CSV records the measurements from this project; graphs are
generated from that CSV.

## Configuration

| Parameter | Value |
|---|---:|
| Custom clock period | 8.50 ns |
| Setup uncertainty | 0.30 ns |
| Hold uncertainty | 0.08 ns |
| Focus corner | `ff_n40C_1v65` |
| GLS checkpoint | 22.43 µs |
| Reference clock period | 10.00 ns |
| PVT corners | 13 |

## GLS checkpoint observations

| Signal | RTL | Post-synthesis GLS |
|---|---|---|
| `RV_TO_DAC` | `1100110100` | `1100110100` |
| `OUT_real` | `1` | `1` |
| `OUT_logic` | `1` | `1` |

The recorded RTL and gate-level values match at this checkpoint. This is a
checkpoint comparison, not exhaustive formal equivalence.

## Focus corner: ff_n40C_1v65

| Metric | Reference | Custom |
|---|---:|---:|
| Setup WNS | +2.32 ns | +0.52 ns |
| Hold WNS | +0.26 ns | +0.18 ns |

## Multi-corner WNS results (ns)

| PVT corner | Ref setup | Ref hold | Custom setup | Custom hold |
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

Negative setup WNS indicates a setup violation. All recorded custom hold
WNS values are positive. The worst custom setup result is -54.62 ns at
`ss_n40C_1v28`; the smallest custom hold margin is +0.12 ns at
`ff_100C_1v95`.

## Critical paths

**Focus setup (`ff_n40C_1v65`):** `_10218_` to `_9527_`; arrival 7.53 ns,
required 8.05 ns, slack +0.52 ns. The recorded path includes inverter, NOR,
NAND and AOI logic; a net had fanout 132.

**Worst setup (`ss_n40C_1v28`):** `_10249_` to `_9249_`; arrival 62.23 ns,
required 7.61 ns, slack -54.62 ns. Recorded high-delay cells include
`_5120_` (20.12 ns) and `_5164_` (11.72 ns); a path net had fanout 63.

**Worst hold (`ss_n40C_1v28`):** `_10370_` to `_10106_`; arrival 1.46 ns,
required -0.30 ns, slack +1.76 ns.

## Frequency estimates

Focus corner: `Tmin = 7.53 + 0.15 + 0.30 = 7.98 ns`,
so `Fmax ≈ 125.31 MHz`.

Typical corner under custom constraints: `Tmin = 8.50 + 0.35 = 8.85 ns`,
so `Fmax ≈ 112.99 MHz`.

These are estimates under the timing model used, not post-clock-tree or
extracted-parasitic frequency measurements.

## Modelling limitation

The PLL output clock did not propagate to sequential clock pins in the
recorded OpenSTA setup. Register-to-register timing was obtained by creating
clocks directly on flip-flop clock pins. Therefore these results do not model
PLL clock propagation, clock-tree insertion delay, clock skew or extracted
interconnect parasitics.

## Contents

- `results/corner_summary.csv`: 13-corner reference/custom setup and hold WNS.
- `constraints/`: reference and assignment-specific custom SDC.
- `scripts/generate_graphs.py`: graph-generation script.
- `graphs/`: graphs generated from the included CSV.

Run `python3 scripts/generate_graphs.py` from the repository root to
regenerate the graphs. Requires Python 3 and Matplotlib.

Original screenshots and hand-drawn assignment evidence are not included;
add only the actual original evidence files when available.
