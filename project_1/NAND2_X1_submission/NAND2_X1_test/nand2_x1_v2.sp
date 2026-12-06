* NAND2_X1 schematic netlist for HSPICE, every transistor has 4 fins (EE 5324 Project 1)
* Card style and parameters follow the course example inverter.sp
.SUBCKT nand2_x1 a b y vdd vss
mp1 y a vdd vdd pch_svt_mac l=16e-9 nfin=4 w=154e-9 multi=1 nf=1 sa=90e-9 sb=90e-9
mp2 y b vdd vdd pch_svt_mac l=16e-9 nfin=4 w=154e-9 multi=1 nf=1 sa=90e-9 sb=90e-9
mn1 y a n1 vss nch_svt_mac l=16e-9 nfin=4 w=154e-9 multi=1 nf=1 sa=90e-9 sb=90e-9
mn2 n1 b vss vss nch_svt_mac l=16e-9 nfin=4 w=154e-9 multi=1 nf=1 sa=90e-9 sb=90e-9
.ENDS nand2_x1
