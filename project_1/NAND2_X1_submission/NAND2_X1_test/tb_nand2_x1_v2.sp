* Testbench for NAND2_X1, typical corner, 70 C. First line is a comment on purpose.
.temp 70
.param vdd=0.8
* TSMC 16nm typical corner models, the same call the course example run_inverter.sp uses
.lib /project/F25-EE5323/N16ADFP_iPDK/Tech/SPICE/N16ADFP_SPICE_MODEL/n16adfp_spice_model_v1d0_usage.l TTMacro_MOS_MOSCAP
.inc "nand2_x1_v2.sp"

vdd vdd 0 dc 'vdd'
vss vss 0 dc 0

* Input sequence, 25 ps rise and fall (0 to 100 percent). States 00, 10, 11, 01, 11, 10, 00 each last 300 ps.
va a 0 pwl(0 0 300p 0 325p 'vdd' 900p 'vdd' 925p 0 1200p 0 1225p 'vdd' 1800p 'vdd' 1825p 0 2100p 0)
vb b 0 pwl(0 0 600p 0 625p 'vdd' 1500p 'vdd' 1525p 0 2100p 0)

* Device under test
xdut a b y vdd vss nand2_x1

* FO4 load. Four copies of the same cell with both inputs tied together form an inverter, one per fanout.
xl1 y y yl1 vdd vss nand2_x1
xl2 y y yl2 vdd vss nand2_x1
xl3 y y yl3 vdd vss nand2_x1
xl4 y y yl4 vdd vss nand2_x1

.tran 1p 2.1n
.option post=1 probe

* Delays at 50 percent of the supply. Each line covers one input to output arc with the other input held high.
.meas tran tphl_b trig v(b) val='vdd/2' rise=1 targ v(y) val='vdd/2' fall=1
.meas tran tphl_a trig v(a) val='vdd/2' rise=2 targ v(y) val='vdd/2' fall=2
.meas tran tplh_a trig v(a) val='vdd/2' fall=1 targ v(y) val='vdd/2' rise=1
.meas tran tplh_b trig v(b) val='vdd/2' fall=1 targ v(y) val='vdd/2' rise=2
.meas tran y_high_00 find v(y) at=250p
.meas tran y_high_10 find v(y) at=550p
.meas tran y_low_11   find v(y) at=850p
.meas tran y_high_01  find v(y) at=1150p
.meas tran y_low_11b  find v(y) at=1450p
.meas tran y_high_10b find v(y) at=1750p
.end
