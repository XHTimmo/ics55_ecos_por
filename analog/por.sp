* ICS55 1.2 V POR prototype. Ideal passives pending PDK mapping.
.subckt por_inv a y vp vn
Xp y a vp vp pm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xn y a vn vn nm1p2_svt_lp w=0.5u l=0.12u nf=1 mr=1
.ends por_inv

.subckt por_core_detect vdd vss good
* Resistive feedback raises the sense voltage after power-good.
Rtop vdd sense 400k
Rbot sense vss 600k
Rfb good sense 4meg
Rload vdd det 250k
Xdet det sense vss vss nm1p2_svt_lp w=1u l=0.5u nf=1 mr=1
Xgood det good vdd vss por_inv
Rstart good vss 5meg
.ends por_core_detect

.subckt por_release good vdd vss rst_n
Xbad good bad vdd vss por_inv
* Asynchronous discharge and delayed release.
Rout rst_n vss 5meg
Rdelay good timer 1meg
Cdelay timer vss 1p
Xclear timer bad vss vss nm1p2_svt_lp w=3u l=0.12u nf=1 mr=1
Xbuf1 timer inv vdd vss por_inv
* NOR(inv,bad) asserts reset without waiting for timer discharge.
Xp1 pullup inv vdd vdd pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xp2 rst_n bad pullup vdd pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xn1 rst_n inv vss vss nm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xn2 rst_n bad vss vss nm1p2_lvt_lp w=6u l=0.12u nf=1 mr=1
.ends por_release

.subckt ics55_por vdd vss rst_n
Xcore vdd vss good por_core_detect
Xdelay good vdd vss rst_n por_release
.ends ics55_por

* Local IO detector. Feedback stays entirely in the IO domain.
.subckt por_io_detect vio vss ok
Rtop vio sense 1meg
Rbot sense vss 420k
Rfb ok sense 10meg
Rload vio det 300k
Xdet det sense vss vss nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xp ok det vio vio pmod3p3_lp w=4u l=0.5u nf=1 mr=1
Xn ok det vss vss nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Rstart ok vss 5meg
.ends por_io_detect

* IO drives only the gate of an OD33 transistor. No shared pull-up.
.subckt ics55_por_dual vdd vio vss rst_n
Xcore vdd vss core_ok por_core_detect
Xio vio vss io_ok por_io_detect
Rpull vdd io_bad 1meg
Xcross io_bad io_ok vss vss nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xtranslate io_bad io_core vdd vss por_inv
Xpc inhibit core_ok vdd vdd pm1p2_lvt_lp w=2u l=0.12u nf=1 mr=1
Xpi inhibit io_core vdd vdd pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xnc inhibit core_ok mid vss nm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xni mid io_core vss vss nm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xand inhibit good vdd vss por_inv
Xclamp rst_n inhibit vss vss nm1p2_lvt_lp w=4u l=0.12u nf=1 mr=1
Rstart good vss 5meg
Xdelay good vdd vss rst_n por_release
.ends ics55_por_dual
