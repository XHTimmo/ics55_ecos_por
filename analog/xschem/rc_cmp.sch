v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {ICS55   /   rc_cmp     Input pair, mirror and output buffer} -260 -180 0 0 0.55 0.55 {layer=4}
C {iopin.sym} -250 0 0 0 {name=P0 lab=sense}
C {iopin.sym} -250 40 0 0 {name=P1 lab=ref}
C {iopin.sym} -250 80 0 0 {name=P2 lab=vio}
C {iopin.sym} -250 120 0 0 {name=P3 lab=g}
C {iopin.sym} -250 160 0 0 {name=P4 lab=bad}
C {iopin.sym} -250 200 0 0 {name=P5 lab=ok}
C {iopin.sym} -250 240 0 0 {name=P6 lab=bias}
C {ics55_pr/pmod3p3_lp.sym} 0 0 0 0 {name=Mtail w=1.6u l=3u nf=1 mr=1}
C {lab_pin.sym} 20 30 0 1 {name=L0_0 lab=src}
C {lab_pin.sym} -20 0 0 0 {name=L0_1 lab=bias}
C {lab_pin.sym} 20 -30 0 1 {name=L0_2 lab=vio}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_3 lab=vio}
C {ics55_pr/pmod3p3_lp.sym} 340 0 0 0 {name=Ma w=5u l=5u nf=1 mr=1}
C {lab_pin.sym} 360 30 0 1 {name=L1_0 lab=l}
C {lab_pin.sym} 320 0 0 0 {name=L1_1 lab=sense}
C {lab_pin.sym} 360 -30 0 1 {name=L1_2 lab=src}
N 360 0 515 0 {}
C {lab_pin.sym} 515 0 0 1 {name=L1_3 lab=vio}
C {ics55_pr/pmod3p3_lp.sym} 680 0 0 0 {name=Mb w=5u l=5u nf=1 mr=1}
C {lab_pin.sym} 700 30 0 1 {name=L2_0 lab=out}
C {lab_pin.sym} 660 0 0 0 {name=L2_1 lab=ref}
C {lab_pin.sym} 700 -30 0 1 {name=L2_2 lab=src}
N 700 0 855 0 {}
C {lab_pin.sym} 855 0 0 1 {name=L2_3 lab=vio}
C {ics55_pr/nmod3p3_lp.sym} 1020 0 0 0 {name=Ml w=5u l=5u nf=1 mr=1}
C {lab_pin.sym} 1040 -30 0 1 {name=L3_0 lab=l}
C {lab_pin.sym} 1000 0 0 0 {name=L3_1 lab=l}
C {lab_pin.sym} 1040 30 0 1 {name=L3_2 lab=g}
N 1040 0 1195 0 {}
C {lab_pin.sym} 1195 0 0 1 {name=L3_3 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1360 0 0 0 {name=Mr w=5u l=5u nf=1 mr=1}
C {lab_pin.sym} 1380 -30 0 1 {name=L4_0 lab=out}
C {lab_pin.sym} 1340 0 0 0 {name=L4_1 lab=l}
C {lab_pin.sym} 1380 30 0 1 {name=L4_2 lab=g}
N 1380 0 1535 0 {}
C {lab_pin.sym} 1535 0 0 1 {name=L4_3 lab=g}
C {ics55_pr/pmod3p3_lp.sym} 0 250 0 0 {name=Mp w=0.7u l=3u nf=1 mr=1}
C {lab_pin.sym} 20 280 0 1 {name=L5_0 lab=bad}
C {lab_pin.sym} -20 250 0 0 {name=L5_1 lab=bias}
C {lab_pin.sym} 20 220 0 1 {name=L5_2 lab=vio}
N 20 250 175 250 {}
C {lab_pin.sym} 175 250 0 1 {name=L5_3 lab=vio}
C {ics55_pr/nmod3p3_lp.sym} 340 250 0 0 {name=Mn w=2u l=1u nf=1 mr=1}
C {lab_pin.sym} 360 220 0 1 {name=L6_0 lab=bad}
C {lab_pin.sym} 320 250 0 0 {name=L6_1 lab=out}
C {lab_pin.sym} 360 280 0 1 {name=L6_2 lab=g}
N 360 250 515 250 {}
C {lab_pin.sym} 515 250 0 1 {name=L6_3 lab=g}
C {ics55_pr/pmod3p3_lp.sym} 680 250 0 0 {name=Mp2 w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 700 280 0 1 {name=L7_0 lab=ok}
C {lab_pin.sym} 660 250 0 0 {name=L7_1 lab=bad}
C {lab_pin.sym} 700 220 0 1 {name=L7_2 lab=vio}
N 700 250 855 250 {}
C {lab_pin.sym} 855 250 0 1 {name=L7_3 lab=vio}
C {ics55_pr/nmod3p3_lp.sym} 1020 250 0 0 {name=Mn2 w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1040 220 0 1 {name=L8_0 lab=ok}
C {lab_pin.sym} 1000 250 0 0 {name=L8_1 lab=bad}
C {lab_pin.sym} 1040 280 0 1 {name=L8_2 lab=g}
N 1040 250 1195 250 {}
C {lab_pin.sym} 1195 250 0 1 {name=L8_3 lab=g}
