# FlashAttention Hardware Accelerator

A SystemVerilog implementation of tiled FlashAttention for EE 5324 VLSI Design II (Spring 2026). The accelerator reads Q, K, and V through a 128-bit HBM interface and writes the attention output back to HBM. The default design is the optimized Milestone 2 RTL. The Milestone 1 baseline is included for comparison.

## Project specifications

| Revision | Use |
| --- | --- |
| [April 16](docs/problem-statements/Project_3_Problem_Statement_Apr16-2.pdf) | Active specification for this repository |
| [April 10](docs/problem-statements/Project_3_Problem_Statement_April10.pdf) | Earlier specification |
| [March 21](docs/problem-statements/Project_3_Problem_Statement_March21.pdf) | Original specification |

## Run the RTL simulation

Run these commands from the repository root with Bash and Icarus Verilog (`iverilog` and `vvp`) installed.

```bash
bash sim/run.sh          # Optimized Milestone 2, all three cases
bash sim/run.sh ms2 1    # Optimized Milestone 2, case 1
bash sim/run.sh ms1      # Milestone 1 baseline, all three cases
```

Each case compares 256 signed Q8.8 output values against the corresponding `fa_tc*_O_flash.txt` golden vector. The test passes when every absolute difference is below 3 LSB and returns a nonzero exit status on failure. Each run writes the output values, simulator log, and VCD waveform to `build/<milestone>/tc<case>/`. The bundled `O_naive` files are additional reference data.

The standalone softmax testbench is preserved with each milestone. It requires four separate input and golden-vector files (`softmax_sij.txt`, `softmax_golden_m.txt`, `softmax_golden_p.txt`, and `softmax_golden_l.txt`) that were absent from the source folder.

## RTL architecture

`flash_attention_top` schedules tiled QKᵀ and PV matrix products, online softmax, output accumulation, and final normalization. Both milestones use a sequence length of 64, head dimension of 4, a query tile of 4 rows, 16-bit Q8.8 inputs and outputs, and 36-bit internal accumulators. The `matmul_unit` broadcasts the operands for each inner-product step to an output-stationary processing-element array. The course starter design supplied the exponential lookup table, softmax, and output-update modules and the original top-level framework and testbench.

Milestone 2 increases the K/V tile width from 16 to 32, retains intermediate accumulators in registers, and combines several controller states. It overlaps the next K/V load with PV computation using double-buffered V data and normalizes all four output rows in parallel.

## Results

| Measurement | Milestone 1 baseline | Milestone 2 optimized |
| --- | ---: | ---: |
| K/V tile width | 16 | 32 |
| K/V tiles per query tile | 4 | 2 |
| Start-to-done cycles in the bundled Icarus RTL simulation | 4,741 | 2,289 |
| Design Compiler register-to-register critical path | 3.08 ns | 4.88 ns |
| Design Compiler cell area | 46,783.64 µm² | 80,584.98 µm² |

All three golden-vector cases passed for each milestone in Icarus Verilog 13.0. The optimized RTL took about 52% fewer cycles in those runs.

## Submission evidence

These files document the original Synopsys VCS, Design Compiler, and PrimeTime runs. The links include the original logs and reports from each submission. The PhD submission has the same optimized design and evidence files as Milestone 2. The Milestone 2 links below serve both submissions.

| Submission | VCS logs and outputs | Synthesis reports | PrimeTime reports | Final write-up |
| --- | --- | --- | --- | --- |
| Milestone 1 | [3 simulation logs](docs/results/ms1-simulation/) | [Design Compiler](docs/results/ms1-design-compiler/) | — | [Milestone 1 PDF](docs/results/Project3_MS1_Report.pdf) |
| Milestone 2 | [3 simulation logs and DUT outputs](docs/results/ms2-simulation/) | [Design Compiler](docs/results/ms2-design-compiler/) | [All 13 PrimeTime reports](docs/results/ms2-primetime/) | [Milestone 2 PDF](docs/results/Final_Report_Project3_MS2.pdf) |

The archived VCS logs show all three cases passing in 4,753 cycles per case for Milestone 1 and 2,289 for Milestone 2 and PhD. The Icarus results above are from the included RTL runner. The Milestone 2 PrimeTime report shows −0.03 ns setup slack and a 7.21 mW power estimate based on propagated activity. The original final reports include waveform and tool screenshots. Reproducing the ASIC flow requires the original tool scripts, generated netlists and parasitics, and licensed cell libraries.

## Repository layout

| Path | Contents |
| --- | --- |
| [`rtl/`](rtl/) | Optimized Milestone 2 RTL |
| [`sim/`](sim/) | Optimized testbenches, simulation runner, and shared vectors |
| [`milestones/ms1-baseline/`](milestones/ms1-baseline/) | Milestone 1 RTL and testbenches |
| [`docs/problem-statements/`](docs/problem-statements/) | All three specification revisions |
| [`docs/results/`](docs/results/) | Original submission logs, DUT outputs, and tool reports |
