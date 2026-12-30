v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {ICS55   /   ics55_por_rc     Dual supply reset and discharge} -260 -180 0 0 0.55 0.55 {layer=4}
C {iopin.sym} -250 0 0 0 {name=P0 lab=c}
C {iopin.sym} -250 40 0 0 {name=P1 lab=io}
C {iopin.sym} -250 80 0 0 {name=P2 lab=g}
C {iopin.sym} -250 120 0 0 {name=P3 lab=rst}
C {rc_detect.sym} 0 0 0 0 {name=Xdet }
C {lab_pin.sym} -80 -40 0 0 {name=L0_0 lab=c}
C {lab_pin.sym} -80 -20 0 0 {name=L0_1 lab=io}
C {lab_pin.sym} -80 0 0 0 {name=L0_2 lab=g}
C {lab_pin.sym} -80 20 0 0 {name=L0_3 lab=core_ok}
C {lab_pin.sym} -80 40 0 0 {name=L0_4 lab=io_ok}
C {chain_Rbleed.sym} 340 0 0 0 {name=XRbleed }
C {lab_pin.sym} 260 -20 0 0 {name=L1_0 lab=c}
C {lab_pin.sym} 260 0 0 0 {name=L1_1 lab=g}
C {lab_pin.sym} 260 20 0 0 {name=L1_2 lab=g}
C {chain_Rpull.sym} 680 0 0 0 {name=XRpull }
C {lab_pin.sym} 600 -20 0 0 {name=L2_0 lab=c}
C {lab_pin.sym} 600 0 0 0 {name=L2_1 lab=inhibit}
C {lab_pin.sym} 600 20 0 0 {name=L2_2 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1020 0 0 0 {name=Mc w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1040 -30 0 1 {name=L3_0 lab=inhibit}
C {lab_pin.sym} 1000 0 0 0 {name=L3_1 lab=core_ok}
C {lab_pin.sym} 1040 30 0 1 {name=L3_2 lab=mid}
N 1040 0 1195 0 {}
C {lab_pin.sym} 1195 0 0 1 {name=L3_3 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1360 0 0 0 {name=Mi w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1380 -30 0 1 {name=L4_0 lab=mid}
C {lab_pin.sym} 1340 0 0 0 {name=L4_1 lab=io_ok}
C {lab_pin.sym} 1380 30 0 1 {name=L4_2 lab=g}
N 1380 0 1535 0 {}
C {lab_pin.sym} 1535 0 0 1 {name=L4_3 lab=g}
C {por_inv.sym} 0 250 0 0 {name=Xgood }
C {lab_pin.sym} -80 220 0 0 {name=L5_0 lab=inhibit}
C {lab_pin.sym} -80 240 0 0 {name=L5_1 lab=good}
C {lab_pin.sym} -80 260 0 0 {name=L5_2 lab=c}
C {lab_pin.sym} -80 280 0 0 {name=L5_3 lab=g}
C {chain_Rhold.sym} 340 250 0 0 {name=XRhold }
C {lab_pin.sym} 260 230 0 0 {name=L6_0 lab=c}
C {lab_pin.sym} 260 250 0 0 {name=L6_1 lab=hold}
C {lab_pin.sym} 260 270 0 0 {name=L6_2 lab=g}
C {ics55_pr/mom_3t.sym} 680 250 0 0 {name=Chold_0 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 680 220 0 0 {name=L7_0 lab=hold}
C {lab_pin.sym} 680 280 0 0 {name=L7_1 lab=g}
N 700 250 855 250 {}
C {lab_pin.sym} 855 250 0 1 {name=L7_2 lab=g}
C {ics55_pr/mom_3t.sym} 1020 250 0 0 {name=Chold_1 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 1020 220 0 0 {name=L8_0 lab=hold}
C {lab_pin.sym} 1020 280 0 0 {name=L8_1 lab=g}
N 1040 250 1195 250 {}
C {lab_pin.sym} 1195 250 0 1 {name=L8_2 lab=g}
C {ics55_pr/pm1p2_lvt_lp.sym} 1360 250 0 0 {name=Mfast w=4u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 1380 280 0 1 {name=L9_0 lab=fast}
C {lab_pin.sym} 1340 250 0 0 {name=L9_1 lab=c}
C {lab_pin.sym} 1380 220 0 1 {name=L9_2 lab=hold}
N 1380 250 1535 250 {}
C {lab_pin.sym} 1535 250 0 1 {name=L9_3 lab=hold}
C {ics55_pr/re_ppo_sab_3t.sym} 0 500 0 0 {name=Rfast_0 w=0.45u l=112.095u mr=1 flag_cc=1}
C {lab_pin.sym} 0 470 0 0 {name=L10_0 lab=fast}
C {lab_pin.sym} 0 530 0 0 {name=L10_1 lab=g}
N 20 500 175 500 {}
C {lab_pin.sym} 175 500 0 1 {name=L10_2 lab=g}
C {ics55_pr/nm1p2_lvt_lp.sym} 340 500 0 0 {name=Mstop w=4u l=0.3u nf=1 mr=1}
C {lab_pin.sym} 360 470 0 1 {name=L11_0 lab=rst}
C {lab_pin.sym} 320 500 0 0 {name=L11_1 lab=fast}
C {lab_pin.sym} 360 530 0 1 {name=L11_2 lab=g}
N 360 500 515 500 {}
C {lab_pin.sym} 515 500 0 1 {name=L11_3 lab=g}
C {ics55_pr/nm1p2_svt_lp.sym} 680 500 0 0 {name=Mdis w=2u l=0.3u nf=1 mr=1}
C {lab_pin.sym} 700 470 0 1 {name=L12_0 lab=timer}
C {lab_pin.sym} 660 500 0 0 {name=L12_1 lab=fast}
C {lab_pin.sym} 700 530 0 1 {name=L12_2 lab=g}
N 700 500 855 500 {}
C {lab_pin.sym} 855 500 0 1 {name=L12_3 lab=g}
C {ics55_pr/re_ppo_sab_3t.sym} 1020 500 0 0 {name=Rio_0 w=0.45u l=168.170u mr=1 flag_cc=1}
C {lab_pin.sym} 1020 470 0 0 {name=L13_0 lab=io}
C {lab_pin.sym} 1020 530 0 0 {name=L13_1 lab=ihold}
N 1040 500 1195 500 {}
C {lab_pin.sym} 1195 500 0 1 {name=L13_2 lab=g}
C {ics55_pr/mom_3t.sym} 1360 500 0 0 {name=Cio_0 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 1360 470 0 0 {name=L14_0 lab=ihold}
C {lab_pin.sym} 1360 530 0 0 {name=L14_1 lab=g}
N 1380 500 1535 500 {}
C {lab_pin.sym} 1535 500 0 1 {name=L14_2 lab=g}
C {ics55_pr/mom_3t.sym} 0 750 0 0 {name=Cio_1 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 0 720 0 0 {name=L15_0 lab=ihold}
C {lab_pin.sym} 0 780 0 0 {name=L15_1 lab=g}
N 20 750 175 750 {}
C {lab_pin.sym} 175 750 0 1 {name=L15_2 lab=g}
C {ics55_pr/pmod3p3_lp.sym} 340 750 0 0 {name=Mifast w=4u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 360 780 0 1 {name=L16_0 lab=ifast}
C {lab_pin.sym} 320 750 0 0 {name=L16_1 lab=io}
C {lab_pin.sym} 360 720 0 1 {name=L16_2 lab=ihold}
N 360 750 515 750 {}
C {lab_pin.sym} 515 750 0 1 {name=L16_3 lab=ihold}
C {ics55_pr/re_ppo_sab_3t.sym} 680 750 0 0 {name=Rifast_0 w=0.45u l=56.020u mr=1 flag_cc=1}
C {lab_pin.sym} 680 720 0 0 {name=L17_0 lab=ifast}
C {lab_pin.sym} 680 780 0 0 {name=L17_1 lab=g}
N 700 750 855 750 {}
C {lab_pin.sym} 855 750 0 1 {name=L17_2 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1020 750 0 0 {name=Midis w=4u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1040 720 0 1 {name=L18_0 lab=timer}
C {lab_pin.sym} 1000 750 0 0 {name=L18_1 lab=ifast}
C {lab_pin.sym} 1040 780 0 1 {name=L18_2 lab=g}
N 1040 750 1195 750 {}
C {lab_pin.sym} 1195 750 0 1 {name=L18_3 lab=g}
C {chain_Rd.sym} 1360 750 0 0 {name=XRd }
C {lab_pin.sym} 1280 730 0 0 {name=L19_0 lab=good}
C {lab_pin.sym} 1280 750 0 0 {name=L19_1 lab=timer}
C {lab_pin.sym} 1280 770 0 0 {name=L19_2 lab=g}
C {ics55_pr/mom_3t.sym} 0 1000 0 0 {name=Cd_0 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 0 970 0 0 {name=L20_0 lab=timer}
C {lab_pin.sym} 0 1030 0 0 {name=L20_1 lab=g}
N 20 1000 175 1000 {}
C {lab_pin.sym} 175 1000 0 1 {name=L20_2 lab=g}
C {ics55_pr/mom_3t.sym} 340 1000 0 0 {name=Cd_1 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 340 970 0 0 {name=L21_0 lab=timer}
C {lab_pin.sym} 340 1030 0 0 {name=L21_1 lab=g}
N 360 1000 515 1000 {}
C {lab_pin.sym} 515 1000 0 1 {name=L21_2 lab=g}
C {ics55_pr/mom_3t.sym} 680 1000 0 0 {name=Cd_2 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 680 970 0 0 {name=L22_0 lab=timer}
C {lab_pin.sym} 680 1030 0 0 {name=L22_1 lab=g}
N 700 1000 855 1000 {}
C {lab_pin.sym} 855 1000 0 1 {name=L22_2 lab=g}
C {ics55_pr/mom_3t.sym} 1020 1000 0 0 {name=Cd_3 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 1020 970 0 0 {name=L23_0 lab=timer}
C {lab_pin.sym} 1020 1030 0 0 {name=L23_1 lab=g}
N 1040 1000 1195 1000 {}
C {lab_pin.sym} 1195 1000 0 1 {name=L23_2 lab=g}
C {ics55_pr/mom_3t.sym} 1360 1000 0 0 {name=Cd_4 lf=20.955u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 1360 970 0 0 {name=L24_0 lab=timer}
C {lab_pin.sym} 1360 1030 0 0 {name=L24_1 lab=g}
N 1380 1000 1535 1000 {}
C {lab_pin.sym} 1535 1000 0 1 {name=L24_2 lab=g}
C {ics55_pr/nm1p2_svt_lp.sym} 0 1250 0 0 {name=Mclear w=3u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 20 1220 0 1 {name=L25_0 lab=timer}
C {lab_pin.sym} -20 1250 0 0 {name=L25_1 lab=inhibit}
C {lab_pin.sym} 20 1280 0 1 {name=L25_2 lab=g}
N 20 1250 175 1250 {}
C {lab_pin.sym} 175 1250 0 1 {name=L25_3 lab=g}
C {por_inv.sym} 340 1250 0 0 {name=Xinv }
C {lab_pin.sym} 260 1220 0 0 {name=L26_0 lab=timer}
C {lab_pin.sym} 260 1240 0 0 {name=L26_1 lab=inv}
C {lab_pin.sym} 260 1260 0 0 {name=L26_2 lab=c}
C {lab_pin.sym} 260 1280 0 0 {name=L26_3 lab=g}
C {ics55_pr/pm1p2_svt_lp.sym} 680 1250 0 0 {name=Mp1 w=2u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 700 1280 0 1 {name=L27_0 lab=pu}
C {lab_pin.sym} 660 1250 0 0 {name=L27_1 lab=inv}
C {lab_pin.sym} 700 1220 0 1 {name=L27_2 lab=c}
N 700 1250 855 1250 {}
C {lab_pin.sym} 855 1250 0 1 {name=L27_3 lab=c}
C {ics55_pr/pm1p2_svt_lp.sym} 1020 1250 0 0 {name=Mp2 w=2u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 1040 1280 0 1 {name=L28_0 lab=rst}
C {lab_pin.sym} 1000 1250 0 0 {name=L28_1 lab=inhibit}
C {lab_pin.sym} 1040 1220 0 1 {name=L28_2 lab=pu}
N 1040 1250 1195 1250 {}
C {lab_pin.sym} 1195 1250 0 1 {name=L28_3 lab=c}
C {ics55_pr/nm1p2_svt_lp.sym} 1360 1250 0 0 {name=Mn1 w=1u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 1380 1220 0 1 {name=L29_0 lab=rst}
C {lab_pin.sym} 1340 1250 0 0 {name=L29_1 lab=inv}
C {lab_pin.sym} 1380 1280 0 1 {name=L29_2 lab=g}
N 1380 1250 1535 1250 {}
C {lab_pin.sym} 1535 1250 0 1 {name=L29_3 lab=g}
C {ics55_pr/nm1p2_svt_lp.sym} 0 1500 0 0 {name=Mn2 w=2u l=0.12u nf=1 mr=1}
C {lab_pin.sym} 20 1470 0 1 {name=L30_0 lab=rst}
C {lab_pin.sym} -20 1500 0 0 {name=L30_1 lab=inhibit}
C {lab_pin.sym} 20 1530 0 1 {name=L30_2 lab=g}
N 20 1500 175 1500 {}
C {lab_pin.sym} 175 1500 0 1 {name=L30_3 lab=g}
