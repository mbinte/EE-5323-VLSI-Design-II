EE 5324 Project 2, 4 word x 4 bit register file, UMN ID binte005

Report_Project2_binte005.pdf   final report
P2RF_v003/                     Virtuoso library with all cells used by the register file
                               dff, col4x1, clkgate, array4x4, dec2to4, rf4x4 (top), each with schematic and symbol
simulation/                    HSPICE netlist and testbenches
  rf_v004.sp                   transistor level netlist of all cells (top cell rf4x4)
  tb_dec_v003.sp               decoder alone, all codes and enable
  tb_rf_func_v004.sp           full RF functional test at 100 ps period
  tb_rf_delay_v005.sp          RE to Data_out and WE to bit cell delays, 100 ps period
  tb_rf_fmax_v003.sp           same functional sequence at 40 ps period (25 GHz, maximum frequency)
README.txt                     this file

Run a testbench with hspice -i tb_rf_fmax_v003.sp -o out from inside the simulation folder.
The testbenches include rf_v004.sp from the same folder and use the TTMacro_MOS_MOSCAP corner of tsmc16.lib at 70 C.
Inputs use 17 ps rise time and 22 ps fall time. Library path on the server is /home/binte005/EE5324_STDCELL/virtuoso/P2RF_v003
