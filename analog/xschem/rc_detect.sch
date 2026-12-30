v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {ICS55   /   rc_detect     Reference and rail monitors} -260 -180 0 0 0.55 0.55 {layer=4}
C {iopin.sym} -250 0 0 0 {name=P0 lab=c}
C {iopin.sym} -250 40 0 0 {name=P1 lab=io}
C {iopin.sym} -250 80 0 0 {name=P2 lab=g}
C {iopin.sym} -250 120 0 0 {name=P3 lab=cg}
C {iopin.sym} -250 160 0 0 {name=P4 lab=ig}
C {ics55_pr/pmod3p3_lp.sym} 0 0 0 0 {name=Mbias w=2.8u l=3u nf=1 mr=1}
C {lab_pin.sym} 20 30 0 1 {name=L0_0 lab=bias}
C {lab_pin.sym} -20 0 0 0 {name=L0_1 lab=bias}
C {lab_pin.sym} 20 -30 0 1 {name=L0_2 lab=io}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_3 lab=io}
C {chain_Rbias.sym} 340 0 0 0 {name=XRbias }
C {lab_pin.sym} 260 -20 0 0 {name=L1_0 lab=bias}
C {lab_pin.sym} 260 0 0 0 {name=L1_1 lab=g}
C {lab_pin.sym} 260 20 0 0 {name=L1_2 lab=g}
C {ics55_pr/mom_3t.sym} 680 0 0 0 {name=Cbias_0 lf=16.900u nf=16 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 680 -30 0 0 {name=L2_0 lab=io}
C {lab_pin.sym} 680 30 0 0 {name=L2_1 lab=bias}
N 700 0 855 0 {}
C {lab_pin.sym} 855 0 0 1 {name=L2_2 lab=g}
C {chain_Rh.sym} 1020 0 0 0 {name=XRh }
C {lab_pin.sym} 940 -20 0 0 {name=L3_0 lab=io}
C {lab_pin.sym} 940 0 0 0 {name=L3_1 lab=h}
C {lab_pin.sym} 940 20 0 0 {name=L3_2 lab=g}
C {chain_Rl.sym} 1360 0 0 0 {name=XRl }
C {lab_pin.sym} 1280 -20 0 0 {name=L4_0 lab=io}
C {lab_pin.sym} 1280 0 0 0 {name=L4_1 lab=l}
C {lab_pin.sym} 1280 20 0 0 {name=L4_2 lab=g}
C {ics55_pr/vpnp1p2_2x_lp.sym} 0 250 0 0 {name=h }
C {lab_pin.sym} 20 220 0 1 {name=L5_0 lab=g}
C {lab_pin.sym} -20 250 0 0 {name=L5_1 lab=g}
C {lab_pin.sym} 20 280 0 1 {name=L5_2 lab=h}
C {ics55_pr/vpnp1p2_10x_lp.sym} 340 250 0 0 {name=l }
C {lab_pin.sym} 360 220 0 1 {name=L6_0 lab=g}
C {lab_pin.sym} 320 250 0 0 {name=L6_1 lab=g}
C {lab_pin.sym} 360 280 0 1 {name=L6_2 lab=l}
C {chain_Rlead.sym} 680 250 0 0 {name=XRlead }
C {lab_pin.sym} 600 230 0 0 {name=L7_0 lab=io}
C {lab_pin.sym} 600 250 0 0 {name=L7_1 lab=lead}
C {lab_pin.sym} 600 270 0 0 {name=L7_2 lab=g}
C {ics55_pr/mom_3t.sym} 1020 250 0 0 {name=Ci_0 lf=19.000u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 1020 220 0 0 {name=L8_0 lab=lead}
C {lab_pin.sym} 1020 280 0 0 {name=L8_1 lab=si}
N 1040 250 1195 250 {}
C {lab_pin.sym} 1195 250 0 1 {name=L8_2 lab=g}
C {chain_Ri.sym} 1360 250 0 0 {name=XRi }
C {lab_pin.sym} 1280 230 0 0 {name=L9_0 lab=io}
C {lab_pin.sym} 1280 250 0 0 {name=L9_1 lab=si}
C {lab_pin.sym} 1280 270 0 0 {name=L9_2 lab=g}
C {chain_Ril.sym} 0 500 0 0 {name=XRil }
C {lab_pin.sym} -80 480 0 0 {name=L10_0 lab=si}
C {lab_pin.sym} -80 500 0 0 {name=L10_1 lab=l}
C {lab_pin.sym} -80 520 0 0 {name=L10_2 lab=g}
C {chain_Rig.sym} 340 500 0 0 {name=XRig }
C {lab_pin.sym} 260 480 0 0 {name=L11_0 lab=si}
C {lab_pin.sym} 260 500 0 0 {name=L11_1 lab=fi}
C {lab_pin.sym} 260 520 0 0 {name=L11_2 lab=g}
C {chain_Rih.sym} 680 500 0 0 {name=XRih }
C {lab_pin.sym} 600 480 0 0 {name=L12_0 lab=fi}
C {lab_pin.sym} 600 500 0 0 {name=L12_1 lab=g}
C {lab_pin.sym} 600 520 0 0 {name=L12_2 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1020 500 0 0 {name=Mi w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1040 470 0 1 {name=L13_0 lab=fi}
C {lab_pin.sym} 1000 500 0 0 {name=L13_1 lab=ib}
C {lab_pin.sym} 1040 530 0 1 {name=L13_2 lab=g}
N 1040 500 1195 500 {}
C {lab_pin.sym} 1195 500 0 1 {name=L13_3 lab=g}
C {rc_cmp.sym} 1360 500 0 0 {name=Xio }
C {lab_pin.sym} 1280 440 0 0 {name=L14_0 lab=si}
C {lab_pin.sym} 1280 460 0 0 {name=L14_1 lab=h}
C {lab_pin.sym} 1280 480 0 0 {name=L14_2 lab=io}
C {lab_pin.sym} 1280 500 0 0 {name=L14_3 lab=g}
C {lab_pin.sym} 1280 520 0 0 {name=L14_4 lab=ib}
C {lab_pin.sym} 1280 540 0 0 {name=L14_5 lab=ig}
C {lab_pin.sym} 1280 560 0 0 {name=L14_6 lab=bias}
C {chain_Ra.sym} 0 750 0 0 {name=XRa }
C {lab_pin.sym} -80 730 0 0 {name=L15_0 lab=h}
C {lab_pin.sym} -80 750 0 0 {name=L15_1 lab=ref}
C {lab_pin.sym} -80 770 0 0 {name=L15_2 lab=g}
C {chain_Rb.sym} 340 750 0 0 {name=XRb }
C {lab_pin.sym} 260 730 0 0 {name=L16_0 lab=ref}
C {lab_pin.sym} 260 750 0 0 {name=L16_1 lab=g}
C {lab_pin.sym} 260 770 0 0 {name=L16_2 lab=g}
C {ics55_pr/mom_3t.sym} 680 750 0 0 {name=Cc_0 lf=25.500u nf=80 bm=1 tm=3 mr=1 shielding=0}
C {lab_pin.sym} 680 720 0 0 {name=L17_0 lab=c}
C {lab_pin.sym} 680 780 0 0 {name=L17_1 lab=sc}
N 700 750 855 750 {}
C {lab_pin.sym} 855 750 0 1 {name=L17_2 lab=g}
C {chain_Rpresent.sym} 1020 750 0 0 {name=XRpresent }
C {lab_pin.sym} 940 730 0 0 {name=L18_0 lab=io}
C {lab_pin.sym} 940 750 0 0 {name=L18_1 lab=absent}
C {lab_pin.sym} 940 770 0 0 {name=L18_2 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 1360 750 0 0 {name=Mpresent w=2u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 1380 720 0 1 {name=L19_0 lab=absent}
C {lab_pin.sym} 1340 750 0 0 {name=L19_1 lab=c}
C {lab_pin.sym} 1380 780 0 1 {name=L19_2 lab=g}
N 1380 750 1535 750 {}
C {lab_pin.sym} 1535 750 0 1 {name=L19_3 lab=g}
C {ics55_pr/pmod3p3_lp.sym} 0 1000 0 0 {name=Mpp w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 20 1030 0 1 {name=L20_0 lab=enable}
C {lab_pin.sym} -20 1000 0 0 {name=L20_1 lab=absent}
C {lab_pin.sym} 20 970 0 1 {name=L20_2 lab=io}
N 20 1000 175 1000 {}
C {lab_pin.sym} 175 1000 0 1 {name=L20_3 lab=io}
C {ics55_pr/nmod3p3_lp.sym} 340 1000 0 0 {name=Mpn w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 360 970 0 1 {name=L21_0 lab=enable}
C {lab_pin.sym} 320 1000 0 0 {name=L21_1 lab=absent}
C {lab_pin.sym} 360 1030 0 1 {name=L21_2 lab=g}
N 360 1000 515 1000 {}
C {lab_pin.sym} 515 1000 0 1 {name=L21_3 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 680 1000 0 0 {name=Miso w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 700 970 0 1 {name=L22_0 lab=link}
C {lab_pin.sym} 660 1000 0 0 {name=L22_1 lab=enable}
C {lab_pin.sym} 700 1030 0 1 {name=L22_2 lab=c}
N 700 1000 855 1000 {}
C {lab_pin.sym} 855 1000 0 1 {name=L22_3 lab=g}
C {chain_Rc.sym} 1020 1000 0 0 {name=XRc }
C {lab_pin.sym} 940 980 0 0 {name=L23_0 lab=link}
C {lab_pin.sym} 940 1000 0 0 {name=L23_1 lab=sc}
C {lab_pin.sym} 940 1020 0 0 {name=L23_2 lab=g}
C {chain_Rcl.sym} 1360 1000 0 0 {name=XRcl }
C {lab_pin.sym} 1280 980 0 0 {name=L24_0 lab=sc}
C {lab_pin.sym} 1280 1000 0 0 {name=L24_1 lab=l}
C {lab_pin.sym} 1280 1020 0 0 {name=L24_2 lab=g}
C {chain_Rcg.sym} 0 1250 0 0 {name=XRcg }
C {lab_pin.sym} -80 1230 0 0 {name=L25_0 lab=sc}
C {lab_pin.sym} -80 1250 0 0 {name=L25_1 lab=fc}
C {lab_pin.sym} -80 1270 0 0 {name=L25_2 lab=g}
C {chain_Rch.sym} 340 1250 0 0 {name=XRch }
C {lab_pin.sym} 260 1230 0 0 {name=L26_0 lab=fc}
C {lab_pin.sym} 260 1250 0 0 {name=L26_1 lab=g}
C {lab_pin.sym} 260 1270 0 0 {name=L26_2 lab=g}
C {ics55_pr/nmod3p3_lp.sym} 680 1250 0 0 {name=Mc w=1u l=0.5u nf=1 mr=1}
C {lab_pin.sym} 700 1220 0 1 {name=L27_0 lab=fc}
C {lab_pin.sym} 660 1250 0 0 {name=L27_1 lab=cb}
C {lab_pin.sym} 700 1280 0 1 {name=L27_2 lab=g}
N 700 1250 855 1250 {}
C {lab_pin.sym} 855 1250 0 1 {name=L27_3 lab=g}
C {rc_cmp.sym} 1020 1250 0 0 {name=Xcore }
C {lab_pin.sym} 940 1190 0 0 {name=L28_0 lab=sc}
C {lab_pin.sym} 940 1210 0 0 {name=L28_1 lab=ref}
C {lab_pin.sym} 940 1230 0 0 {name=L28_2 lab=io}
C {lab_pin.sym} 940 1250 0 0 {name=L28_3 lab=g}
C {lab_pin.sym} 940 1270 0 0 {name=L28_4 lab=cb}
C {lab_pin.sym} 940 1290 0 0 {name=L28_5 lab=cg}
C {lab_pin.sym} 940 1310 0 0 {name=L28_6 lab=bias}
