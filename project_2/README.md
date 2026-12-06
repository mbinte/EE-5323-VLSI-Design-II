# EE 5324 Project 2, 4 word x 4 bit register file (TSMC N16ADFP)

A register file with 4 words of 4 bits, one write port and one read port, built from static master slave DFF cells.
Designed and verified in HSPICE and drawn in Virtuoso for EE 5324 VLSI Design II at the University of Minnesota.

## Main results

| Item | Result |
|---|---|
| Function | All read, write and concurrent cases pass, maximum error 0.077 V at 40 ps (limit 0.08 V) |
| Minimum period | 40 ps, maximum frequency 25 GHz (39 ps fails) |
| Area | 532 transistors, 582 fins |
| Quality metric (fins x T^2) | 582 x (40 ps)^2 = 931,200 fin ps^2 |
| Read delay, Clk and RE to Data_out | 20.15 ps (fastest) to 25.22 ps (slowest) |
| Write delay, Clk and WE to bit cell | 11.97 ps (fastest) to 16.08 ps (slowest) |
| Decoder | 36 transistors, all RVT, minimum size by logical effort |
| Corner | TTMacro_MOS_MOSCAP, 70 C, VDD 0.8 V, 17 ps rise, 22 ps fall, 1 fF output load |

The slowest path is a write and read of the same word in the same cycle, where the new data passes through to the output. The fastest read is a normal read where the output rises.

## How the design works

![Top level](figures/diagrams/fig_rf4x4_top.png)

Two identical 2 to 4 decoders look at the raw inputs. One decodes the write address with WE as enable and the other decodes the read address with RE as enable.
The array samples the decoder outputs at the rising clock edge, so the decoders are not in the clock to output path.
A write clock gate per word makes a gated clock for only the addressed word. A registered read word line per word opens the read transmission gates of that word.
A keeper on each read bit line holds Data_out when RE is low.

### Bit cell (dff, 16 transistors)

![dff block diagram](figures/diagrams/fig_dff.png)

Virtuoso schematic.

![dff schematic](figures/schematics_white/shot_01.png)

### Column (col4x1, 80 transistors)

![col4x1 block diagram](figures/diagrams/fig_col4x1.png)

![col4x1 schematic](figures/schematics_white/shot_02.png)

### Array (array4x4, 460 transistors)

![array block diagram](figures/diagrams/fig_array4x4.png)

![array schematic](figures/schematics_white/shot_03.png)

Write clock gate (14 transistors per word).

![clkgate block diagram](figures/diagrams/fig_clkgate.png)

![clkgate schematic](figures/schematics_white/shot_07.png)

### Decoder (dec2to4, 36 transistors, RVT)

![decoder block diagram](figures/diagrams/fig_dec2to4.png)

![decoder schematic](figures/schematics_white/shot_05.png)

One decoder row at larger size.

![decoder row](figures/schematics_white/shot_08.png)

| EN | A1 | A0 | WL3 | WL2 | WL1 | WL0 |
|---|---|---|---|---|---|---|
| 0 | x | x | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 |

Logical effort of the address path is G = 2, B = 2, H = 1, so F = 4 over three stages. The stage effort is 1.59, below the optimum, so every gate stays at one fin.

### Top level (rf4x4)

![rf4x4 schematic](figures/schematics_white/shot_06.png)

## Verification highlights

Decoder test over all 12 ordered code transitions and enable.

![decoder waves](figures/waves/wave_dec2to4.png)

Full register file test at 100 ps. A reference model checks Data_out and all 16 cell nodes every cycle.

![RF waves](figures/waves/wave_rf_func_io.png)

![cell nodes](figures/waves/wave_rf_func_cells.png)

Delays aligned to the clock edge, with the fastest and slowest cases highlighted.

![delays](figures/waves/wave_rf_delays.png)

Same test at 40 ps (25 GHz).

![fmax](figures/waves/wave_rf_fmax40.png)

| Period | Max error Data_out | Max error bit cell | Result |
|---|---|---|---|
| 100 ps | 9e-6 V | 1e-4 V | pass |
| 41 ps | 0.035 V | 0.040 V | pass |
| 40 ps | 0.077 V | 0.044 V | pass |
| 39 ps | 0.167 V | 0.048 V | fail |

## Repository layout

| Path | Content |
|---|---|
| `Project2_assignment.pdf` | Assignment text |
| `binte005_Project2/` | Submission folder with report PDF, Virtuoso library P2RF_v003, simulation netlist and testbenches, README.txt |
| `simulation_wave/` | Testbench copies that also save waveforms (used for the figures) |
| `results/raw/` | HSPICE measurement results (.mt0) |
| `figures/` | Virtuoso screenshots (raw and white background), block diagrams, waveform plots |
| `scripts/` | Python scripts that make the diagrams, plots and report, and the server run script |
| `docs/` | Design notes written during the design |

## Reproduce

Simulate on a machine with HSPICE and the tsmc16 models.

```
cd binte005_Project2/simulation
hspice -i tb_rf_fmax_v003.sp -o out
```

Rebuild the figures and the report from the simulation output.

```
python3 scripts/make_diagrams_v004.py figures/diagrams
python3 scripts/plot_waves_v001.py <runs folder> figures/waves
python3 scripts/make_report_v001.py binte005_Project2/Report_Project2_binte005.pdf
```

Compress for Canvas.

```
tar -cvjf binte005_Project2.bz2 binte005_Project2
```

The Virtuoso library path on the university server is `/home/binte005/EE5324_STDCELL/virtuoso/P2RF_v003`.
