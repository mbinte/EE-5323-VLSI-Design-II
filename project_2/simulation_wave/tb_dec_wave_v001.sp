* tb_dec: dec2to4 alone, all codes, all transitions, enable, delays
.lib "tsmc16.lib" TTMacro_MOS_MOSCAP
.temp 70
.option measform=1 ingold=2
.option post=1 probe
.inc "rf_v004.sp"
vdd VDD 0 0.8
vss VSS 0 0
vck ck 0 0
vckb ckb 0 0.8
vA1 A1 0 pwl 0 0.0 350.0p 0.0 367.0p 0.8 450.0p 0.8 472.0p 0.0 550.0p 0.0 567.0p 0.8 650.0p 0.8 672.0p 0.0 750.0p 0.0 767.0p 0.8 850.0p 0.8 872.0p 0.0 950.0p 0.0 967.0p 0.8 1250.0p 0.8 1272.0p 0.0 1650.0p 0.0 1667.0p 0.8 2150.0p 0.8 2172.0p 0.0
vA0 A0 0 pwl 0 0.0 150.0p 0.0 167.0p 0.8 250.0p 0.8 272.0p 0.0 550.0p 0.0 567.0p 0.8 750.0p 0.8 772.0p 0.0 850.0p 0.0 867.0p 0.8 1050.0p 0.8 1072.0p 0.0 1150.0p 0.0 1167.0p 0.8 1250.0p 0.8 1272.0p 0.0 1450.0p 0.0 1467.0p 0.8 1650.0p 0.8 1672.0p 0.0 1750.0p 0.0 1767.0p 0.8 1950.0p 0.8 1972.0p 0.0
vEN EN 0 pwl 0 0.8 1350.0p 0.8 1372.0p 0.0 1550.0p 0.0 1567.0p 0.8 1650.0p 0.8 1672.0p 0.0 1850.0p 0.0 1867.0p 0.8 2050.0p 0.8 2072.0p 0.0
xdut A1 A0 EN WL3 WL2 WL1 WL0 VDD VSS dec2to4
* load: each word line drives the D input of a dff (as in the RF array)
xld0 WL0 ck ckb q0 qb0 VDD VSS dff
xld1 WL1 ck ckb q1 qb1 VDD VSS dff
xld2 WL2 ck ckb q2 qb2 VDD VSS dff
xld3 WL3 ck ckb q3 qb3 VDD VSS dff
.tran 0.2p 2350p
* expected one-hot outputs, checked over the last 20 ps of every step
vwin win 0 pwl 0 0 129.99p 0 130.00p 1 150.00p 1 150.01p 0 229.99p 0 230.00p 1 250.00p 1 250.01p 0 329.99p 0 330.00p 1 350.00p 1 350.01p 0 429.99p 0 430.00p 1 450.00p 1 450.01p 0 529.99p 0 530.00p 1 550.00p 1 550.01p 0 629.99p 0 630.00p 1 650.00p 1 650.01p 0 729.99p 0 730.00p 1 750.00p 1 750.01p 0 829.99p 0 830.00p 1 850.00p 1 850.01p 0 929.99p 0 930.00p 1 950.00p 1 950.01p 0 1029.99p 0 1030.00p 1 1050.00p 1 1050.01p 0 1129.99p 0 1130.00p 1 1150.00p 1 1150.01p 0 1229.99p 0 1230.00p 1 1250.00p 1 1250.01p 0 1329.99p 0 1330.00p 1 1350.00p 1 1350.01p 0 1429.99p 0 1430.00p 1 1450.00p 1 1450.01p 0 1529.99p 0 1530.00p 1 1550.00p 1 1550.01p 0 1629.99p 0 1630.00p 1 1650.00p 1 1650.01p 0 1729.99p 0 1730.00p 1 1750.00p 1 1750.01p 0 1829.99p 0 1830.00p 1 1850.00p 1 1850.01p 0 1929.99p 0 1930.00p 1 1950.00p 1 1950.01p 0 2029.99p 0 2030.00p 1 2050.00p 1 2050.01p 0 2129.99p 0 2130.00p 1 2150.00p 1 2150.01p 0 2229.99p 0 2230.00p 1 2250.00p 1 2250.01p 0
vx0 x0 0 pwl 0 0 124.80p 0 124.90p 0.8 224.80p 0.8 224.90p 0 324.80p 0 324.90p 0.8 424.80p 0.8 424.90p 0 524.80p 0 524.90p 0.8 624.80p 0.8 624.90p 0 724.80p 0 724.90p 0 824.80p 0 824.90p 0 924.80p 0 924.90p 0 1024.80p 0 1024.90p 0 1124.80p 0 1124.90p 0 1224.80p 0 1224.90p 0 1324.80p 0 1324.90p 0.8 1424.80p 0.8 1424.90p 0 1524.80p 0 1524.90p 0 1624.80p 0 1624.90p 0 1724.80p 0 1724.90p 0 1824.80p 0 1824.90p 0 1924.80p 0 1924.90p 0 2024.80p 0 2024.90p 0 2124.80p 0 2124.90p 0 2224.80p 0 2224.90p 0
vx1 x1 0 pwl 0 0 124.80p 0 124.90p 0 224.80p 0 224.90p 0.8 324.80p 0.8 324.90p 0 424.80p 0 424.90p 0 524.80p 0 524.90p 0 624.80p 0 624.90p 0 724.80p 0 724.90p 0.8 824.80p 0.8 824.90p 0 924.80p 0 924.90p 0.8 1024.80p 0.8 1024.90p 0 1124.80p 0 1124.90p 0 1224.80p 0 1224.90p 0 1324.80p 0 1324.90p 0 1424.80p 0 1424.90p 0 1524.80p 0 1524.90p 0 1624.80p 0 1624.90p 0.8 1724.80p 0.8 1724.90p 0 1824.80p 0 1824.90p 0 1924.80p 0 1924.90p 0 2024.80p 0 2024.90p 0 2124.80p 0 2124.90p 0 2224.80p 0 2224.90p 0
vx2 x2 0 pwl 0 0 124.80p 0 124.90p 0 224.80p 0 224.90p 0 324.80p 0 324.90p 0 424.80p 0 424.90p 0.8 524.80p 0.8 524.90p 0 624.80p 0 624.90p 0 724.80p 0 724.90p 0 824.80p 0 824.90p 0.8 924.80p 0.8 924.90p 0 1024.80p 0 1024.90p 0 1124.80p 0 1124.90p 0.8 1224.80p 0.8 1224.90p 0 1324.80p 0 1324.90p 0 1424.80p 0 1424.90p 0 1524.80p 0 1524.90p 0 1624.80p 0 1624.90p 0 1724.80p 0 1724.90p 0 1824.80p 0 1824.90p 0 1924.80p 0 1924.90p 0 2024.80p 0 2024.90p 0.8 2124.80p 0.8 2124.90p 0 2224.80p 0 2224.90p 0
vx3 x3 0 pwl 0 0 124.80p 0 124.90p 0 224.80p 0 224.90p 0 324.80p 0 324.90p 0 424.80p 0 424.90p 0 524.80p 0 524.90p 0 624.80p 0 624.90p 0.8 724.80p 0.8 724.90p 0 824.80p 0 824.90p 0 924.80p 0 924.90p 0 1024.80p 0 1024.90p 0.8 1124.80p 0.8 1124.90p 0 1224.80p 0 1224.90p 0.8 1324.80p 0.8 1324.90p 0 1424.80p 0 1424.90p 0 1524.80p 0 1524.90p 0 1624.80p 0 1624.90p 0 1724.80p 0 1724.90p 0 1824.80p 0 1824.90p 0 1924.80p 0 1924.90p 0.8 2024.80p 0.8 2024.90p 0 2124.80p 0 2124.90p 0 2224.80p 0 2224.90p 0
eerr err 0 vol='v(win)*max(max(abs(v(WL0)-v(x0)),abs(v(WL1)-v(x1))),max(abs(v(WL2)-v(x2)),abs(v(WL3)-v(x3))))'
.meas tran maxerr max v(err)
.meas tran pass param='maxerr<0.08'
* step 0: A1A0=00 EN=1 -> WL0 high
* step 1: A1A0=01 EN=1 -> WL1 high
* step 2: A1A0=00 EN=1 -> WL0 high
* step 3: A1A0=10 EN=1 -> WL2 high
* step 4: A1A0=00 EN=1 -> WL0 high
* step 5: A1A0=11 EN=1 -> WL3 high
* step 6: A1A0=01 EN=1 -> WL1 high
* step 7: A1A0=10 EN=1 -> WL2 high
* step 8: A1A0=01 EN=1 -> WL1 high
* step 9: A1A0=11 EN=1 -> WL3 high
* step 10: A1A0=10 EN=1 -> WL2 high
* step 11: A1A0=11 EN=1 -> WL3 high
* step 12: A1A0=00 EN=1 -> WL0 high
* step 13: A1A0=00 EN=0 -> WL- high
* step 14: A1A0=01 EN=0 -> WL- high
* step 15: A1A0=01 EN=1 -> WL1 high
* step 16: A1A0=10 EN=0 -> WL- high
* step 17: A1A0=11 EN=0 -> WL- high
* step 18: A1A0=11 EN=1 -> WL3 high
* step 19: A1A0=10 EN=1 -> WL2 high
* step 20: A1A0=10 EN=0 -> WL- high
* step 21: A1A0=00 EN=0 -> WL- high
.meas tran tr1_wl1 trig v(A0) val=0.4 td=149.0p rise=1 targ v(WL1) val=0.4 td=149.0p rise=1
.meas tran tf1_wl0 trig v(A0) val=0.4 td=149.0p rise=1 targ v(WL0) val=0.4 td=149.0p fall=1
.meas tran tr2_wl0 trig v(A0) val=0.4 td=249.0p fall=1 targ v(WL0) val=0.4 td=249.0p rise=1
.meas tran tf2_wl1 trig v(A0) val=0.4 td=249.0p fall=1 targ v(WL1) val=0.4 td=249.0p fall=1
.meas tran tr3_wl2 trig v(A1) val=0.4 td=349.0p rise=1 targ v(WL2) val=0.4 td=349.0p rise=1
.meas tran tf3_wl0 trig v(A1) val=0.4 td=349.0p rise=1 targ v(WL0) val=0.4 td=349.0p fall=1
.meas tran tr4_wl0 trig v(A1) val=0.4 td=449.0p fall=1 targ v(WL0) val=0.4 td=449.0p rise=1
.meas tran tf4_wl2 trig v(A1) val=0.4 td=449.0p fall=1 targ v(WL2) val=0.4 td=449.0p fall=1
.meas tran tr5_wl3 trig v(A1) val=0.4 td=549.0p rise=1 targ v(WL3) val=0.4 td=549.0p rise=1
.meas tran tf5_wl0 trig v(A1) val=0.4 td=549.0p rise=1 targ v(WL0) val=0.4 td=549.0p fall=1
.meas tran tr6_wl1 trig v(A1) val=0.4 td=649.0p fall=1 targ v(WL1) val=0.4 td=649.0p rise=1
.meas tran tf6_wl3 trig v(A1) val=0.4 td=649.0p fall=1 targ v(WL3) val=0.4 td=649.0p fall=1
.meas tran tr7_wl2 trig v(A1) val=0.4 td=749.0p rise=1 targ v(WL2) val=0.4 td=749.0p rise=1
.meas tran tf7_wl1 trig v(A1) val=0.4 td=749.0p rise=1 targ v(WL1) val=0.4 td=749.0p fall=1
.meas tran tr8_wl1 trig v(A1) val=0.4 td=849.0p fall=1 targ v(WL1) val=0.4 td=849.0p rise=1
.meas tran tf8_wl2 trig v(A1) val=0.4 td=849.0p fall=1 targ v(WL2) val=0.4 td=849.0p fall=1
.meas tran tr9_wl3 trig v(A1) val=0.4 td=949.0p rise=1 targ v(WL3) val=0.4 td=949.0p rise=1
.meas tran tf9_wl1 trig v(A1) val=0.4 td=949.0p rise=1 targ v(WL1) val=0.4 td=949.0p fall=1
.meas tran tr10_wl2 trig v(A0) val=0.4 td=1049.0p fall=1 targ v(WL2) val=0.4 td=1049.0p rise=1
.meas tran tf10_wl3 trig v(A0) val=0.4 td=1049.0p fall=1 targ v(WL3) val=0.4 td=1049.0p fall=1
.meas tran tr11_wl3 trig v(A0) val=0.4 td=1149.0p rise=1 targ v(WL3) val=0.4 td=1149.0p rise=1
.meas tran tf11_wl2 trig v(A0) val=0.4 td=1149.0p rise=1 targ v(WL2) val=0.4 td=1149.0p fall=1
.meas tran tr12_wl0 trig v(A1) val=0.4 td=1249.0p fall=1 targ v(WL0) val=0.4 td=1249.0p rise=1
.meas tran tf12_wl3 trig v(A1) val=0.4 td=1249.0p fall=1 targ v(WL3) val=0.4 td=1249.0p fall=1
.meas tran tf13_wl0 trig v(EN) val=0.4 td=1349.0p fall=1 targ v(WL0) val=0.4 td=1349.0p fall=1
.meas tran tr15_wl1 trig v(EN) val=0.4 td=1549.0p rise=1 targ v(WL1) val=0.4 td=1549.0p rise=1
.meas tran tf16_wl1 trig v(A1) val=0.4 td=1649.0p rise=1 targ v(WL1) val=0.4 td=1649.0p fall=1
.meas tran tr18_wl3 trig v(EN) val=0.4 td=1849.0p rise=1 targ v(WL3) val=0.4 td=1849.0p rise=1
.meas tran tr19_wl2 trig v(A0) val=0.4 td=1949.0p fall=1 targ v(WL2) val=0.4 td=1949.0p rise=1
.meas tran tf19_wl3 trig v(A0) val=0.4 td=1949.0p fall=1 targ v(WL3) val=0.4 td=1949.0p fall=1
.meas tran tf20_wl2 trig v(EN) val=0.4 td=2049.0p fall=1 targ v(WL2) val=0.4 td=2049.0p fall=1
.probe tran v(A1) v(A0) v(EN) v(WL0) v(WL1) v(WL2) v(WL3)
.end
