v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {ICS55   /   por_inv     Core inverter} -260 -180 0 0 0.55 0.55 {layer=4}
C {iopin.sym} -250 0 0 0 {name=P0 lab=a}
C {iopin.sym} -250 40 0 0 {name=P1 lab=y}
C {iopin.sym} -250 80 0 0 {name=P2 lab=vp}
C {iopin.sym} -250 120 0 0 {name=P3 lab=vn}
C {ics55_pr/pm1p2_svt_lp.sym} 0 0 0 0 {name=Mp w=1u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 20 30 0 1 {name=L0_0 lab=y}
C {lab_pin.sym} -20 0 0 0 {name=L0_1 lab=a}
C {lab_pin.sym} 20 -30 0 1 {name=L0_2 lab=vp}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_3 lab=vp}
C {ics55_pr/nm1p2_svt_lp.sym} 340 0 0 0 {name=Mn w=0.5u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 360 -30 0 1 {name=L1_0 lab=y}
C {lab_pin.sym} 320 0 0 0 {name=L1_1 lab=a}
C {lab_pin.sym} 360 30 0 1 {name=L1_2 lab=vn}
N 360 0 515 0 {}
C {lab_pin.sym} 515 0 0 1 {name=L1_3 lab=vn}
