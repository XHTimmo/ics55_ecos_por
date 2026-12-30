* Dual-rail POR research version, ideal passives.
* PMOS input pair, NMOS mirror. bad is high for sense < ref.
.subckt pr_cmp sense ref vio g bad ok
Rt vio src 4meg
Xa l sense src vio pmod3p3_lp w=1u l=1u nf=1 mr=1
Xb out ref src vio pmod3p3_lp w=1u l=1u nf=1 mr=1
Xl l l g g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xr out l g g nmod3p3_lp w=1u l=1u nf=1 mr=1
Rload vio bad 12meg
Xn bad out g g nmod3p3_lp w=2u l=1u nf=1 mr=1
Xp2 ok bad vio vio pmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xn2 ok bad g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
.ends pr_cmp

.subckt pr_detect c io g cg ig
* Two current densities create VBE and delta-VBE.
Rh io h 2.6meg
Rl io l 9meg
Xh g g h vpnp1p2_2x_lp
Xl g g l vpnp1p2_10x_lp
* IO threshold: compare h to weighted sum of io, l, g.
Ci io si 41f
Ri io si 10meg
Ril si l 775k
Rig si g 11.15meg
Rih si fi 46meg
Xi fi ib g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xio si h io g ib ig pr_cmp
* Core threshold uses attenuated h.
Ra h ref 2.45meg
Rb ref g 7.55meg
Cc c sc 65f
* Only connect the resistive cross-domain path when both rails are live.
Rpresent io absent 12meg
Xpresent absent c g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpp enable absent io io pmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xpn enable absent g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xiso link enable c g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Rc link sc 5meg
Rcl sc l 1.21meg
Rcg sc g 4.08meg
Rch sc fc 32meg
Xc fc cb g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xcore sc ref io g cb cg pr_cmp
.ends pr_detect

.subckt ics55_por_precision c io g rst
Xdet c io g core_ok io_ok pr_detect
* Series OD33 devices translate both flags to Core.
Rbleed c g 20meg
Rpull c inhibit 4meg
Xc inhibit core_ok mid g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xi mid io_ok g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xgood inhibit good c g por_inv
Rstart good g 20meg
* A falling core rail turns on the transient clamp powered by hold.
Rhold c hold 1meg
Chold hold g 1p
Xfast fast c hold hold pm1p2_lvt_lp w=4u l=0.12u nf=1 mr=1
Rfast fast g 200k
Xstop rst fast g g nm1p2_lvt_lp w=4u l=0.3u nf=1 mr=1
Xdis timer fast g g nm1p2_svt_lp w=2u l=0.3u nf=1 mr=1
Rio io ihold 300k
Cio ihold g 1p
Xifast ifast io ihold ihold pmod3p3_lp w=4u l=0.5u nf=1 mr=1
Rifast ifast g 100k
Xidis timer ifast g g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
* Delay release. Inhibit pulls down the output asynchronously.
Rd good timer 5meg
Cd timer g 2.7p
Xclear timer inhibit g g nm1p2_svt_lp w=3u l=0.12u nf=1 mr=1
Xinv timer inv c g por_inv
Xp1 pu inv c c pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xp2 rst inhibit pu c pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xn1 rst inv g g nm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xn2 rst inhibit g g nm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Rout rst g 20meg
.ends ics55_por_precision
