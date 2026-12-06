# EE 5324 Project 1, NAND2_X1 (TSMC N16ADFP)

2 input NAND, drive strength 1, 4 fins per transistor, 16 nm length, SVT devices. HSPICE TT corner, 70 C, VDD 0.8 V.

## Results
| Item | Result |
|---|---|
| Cell size | 0.360 x 0.576 um (0.2074 um2) |
| tphl (B / A rising) | 15.0 ps / 14.2 ps |
| tplh (A / B falling) | 11.3 ps / 11.8 ps |
| LVS | Clean |
| DRC | 71 flags single cell, 324 flags 3x3 array, chip level and environment checks (see report) |

![waveforms](figures/waves/wave_nand2_x1.png)
![switch level](figures/diagrams/fig_nand2_switch.png)
![FO4 testbench](figures/diagrams/fig_fo4_testbench.png)
![layout](figures/screenshots_white/shot_03.png)
![LVS](figures/calibre/lvs_single.png)
![3x3](figures/screenshots_white/shot_05.png)

## Layout of this repo
```
Report_Project1_NAND2_X1.pdf     final report
NAND2_X1_submission/             files to hand in
  Report_Project1_NAND2_X1.pdf
  NAND2_X1.gds                   NAND2_X1 layout (no tap)
  NAND2_X1_tap.gds               layout with tap cell (used for LVS)
  NAND2_X1_test.gds              3x3 array, NAND2_X1_test
  NAND2_X1_test/                 netlist, HSPICE testbench, .mt0 results, truth table
  P1_NAND2, P1_NAND2_tap, P1_NAND2_test   Virtuoso libraries
figures/                         screenshots, diagrams, waveforms, calibre
```
Library names: `P1_NAND2` holds the schematic, symbol and layout of NAND2_X1 and the testbench. `P1_NAND2_tap` holds the layout with the tap cell for LVS. `P1_NAND2_test` holds the 3x3 array.
