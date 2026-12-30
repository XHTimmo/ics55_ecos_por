* RC synthesis input (run map_rc.py before simulation).
* PMOS input pair, NMOS mirror. bad is high for sense < ref.
.subckt rc_cmp sense ref vio g bad ok bias
Xtail src bias vio vio pmod3p3_lp w=1.6u l=3u nf=1 mr=1
Xa l sense src vio pmod3p3_lp w=1u l=1u nf=1 mr=1
Xb out ref src vio pmod3p3_lp w=1u l=1u nf=1 mr=1
Xl l l g g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xr out l g g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xp bad bias vio vio pmod3p3_lp w=0.7u l=3u nf=1 mr=1
Xn bad out g g nmod3p3_lp w=2u l=1u nf=1 mr=1
Xp2 ok bad vio vio pmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xn2 ok bad g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
.ends rc_cmp

.subckt rc_detect c io g cg ig
Xbias bias bias io io pmod3p3_lp w=2.8u l=3u nf=1 mr=1
Rbias bias g 8meg
Cbias io bias 80f
* Two current densities create VBE and delta-VBE.
Rh io h 2.6meg
Rl io l 9meg
Xh g g h vpnp1p2_2x_lp
Xl g g l vpnp1p2_10x_lp
* IO threshold: compare h to weighted sum of io, l, g.
Rlead io lead 680k
Ci lead si 286f
Ri io si 5meg
Ril si l 371k
Rig si fi 4.08meg
Rih fi g 760k
Xi fi ib g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xio si h io g ib ig bias rc_cmp
* Core threshold uses attenuated h.
Ra h ref 2.36meg
Rb ref g 7.64meg
Cc c sc 344f
* Only connect the resistive cross-domain path when both rails are live.
Rpresent io absent 12meg
Xpresent absent c g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpp enable absent io io pmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xpn enable absent g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xiso link enable c g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Rc link sc 5meg
Rcl sc l 1.132meg
Rcg sc fc 3.55meg
Rch fc g 461k
Xc fc cb g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xcore sc ref io g cb cg bias rc_cmp
.ends rc_detect

.subckt ics55_por_rc c io g rst
Xdet c io g core_ok io_ok rc_detect
* Series OD33 devices translate both flags to Core.
Rbleed c g 10meg
Rpull c inhibit 5meg
Xc inhibit core_ok mid g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xi mid io_ok g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xgood inhibit good c g por_inv
* good is driven by Xgood.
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
Cd timer g 2.5p
Xclear timer inhibit g g nm1p2_svt_lp w=3u l=0.12u nf=1 mr=1
Xinv timer inv c g por_inv
Xp1 pu inv c c pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xp2 rst inhibit pu c pm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
Xn1 rst inv g g nm1p2_svt_lp w=1u l=0.12u nf=1 mr=1
Xn2 rst inhibit g g nm1p2_svt_lp w=2u l=0.12u nf=1 mr=1
.ends ics55_por_rc
