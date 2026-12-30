.DEFAULT_GOAL := test
-include local.mk
export YOSYS_MAP STA PDK XSCHEM XSCHEMRC XSCHEM_SHAREDIR
COMMUNITY ?= $(HOME)/ics55-flow.bn9zt2
export COMMUNITY
IV_ROOT ?= $(COMMUNITY)/iv/usr
IVERILOG ?= $(if $(wildcard $(IV_ROOT)/bin/iverilog),$(IV_ROOT)/bin/iverilog,iverilog)
IVFLAGS ?= $(if $(wildcard $(IV_ROOT)/lib/x86_64-linux-gnu/ivl),-B $(IV_ROOT)/lib/x86_64-linux-gnu/ivl)
VVP ?= $(if $(wildcard $(IV_ROOT)/bin/vvp),$(IV_ROOT)/bin/vvp,vvp)
YOSYS ?= yosys
PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
export VVP
export KLAYOUT KLAYOUT_LIBDIR
.PHONY: test rtl synth map schematic layout pv pex mc cosim

test: behavior rtl synth soc

.PHONY: ip-test ip-build ip-package ip-signoff
ip-test: test
	$(IVERILOG) $(IVFLAGS) -g2012 -s p3e_tb -o build/p3e.vvp models/*.sv rtl/por_sync.v tests/p3e_tb.sv
	$(VVP) build/p3e.vvp
	$(IVERILOG) $(IVFLAGS) -g2012 -DR5 -s p3e_tb -o build/p3dr5.vvp models/*.sv rtl/por_sync.v tests/p3e_tb.sv
	$(VVP) build/p3dr5.vvp
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'

IP_VARIANT ?= p3e
IP_FLAGS = $(if $(filter p3dR5,$(IP_VARIANT)),--r5,$(if $(filter p3e,$(IP_VARIANT)),,$(error IP_VARIANT must be p3e or p3dR5)))
ip-build:
	$(PYTHON) ip_flow.py all $(IP_FLAGS)

.PHONY: ip-xor
ip-xor:
	$(PHYS_PYTHON) integration.py

ip-package: ip-test
	$(PYTHON) ip_package.py $(IP_FLAGS)

ip-signoff:
	$(PYTHON) ip_check.py --signoff $(IP_FLAGS)

.PHONY: soc
soc:
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s integration_tb -o build/soc.vvp models/*.sv rtl/por_sync.v tests/integration_tb.sv
	$(VVP) build/soc.vvp

rtl:
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s sync_tb -o build/sync.vvp rtl/por_sync.v tests/sync_tb.sv
	$(VVP) build/sync.vvp

synth:
	mkdir -p build
	$(YOSYS) -q -l build/synth.log -p 'read_verilog rtl/*.v; hierarchy -check -top por_top; synth -top por_top; check -assert; write_verilog -noattr build/top.v'
	$(YOSYS) -q -p 'read_verilog rtl/por_sync.v; synth -top por_sync; check -assert; write_verilog -noattr build/sync.v'
	$(IVERILOG) $(IVFLAGS) -g2012 -s sync_tb -o build/gate.vvp build/sync.v tests/sync_tb.sv
	$(VVP) build/gate.vvp

map: build/rc/por_rc.sp
build/rc/por_rc.sp: analog/rc_source.sp map_rc.py
	$(PYTHON) map_rc.py

schematic: map
	$(PYTHON) schematic.py

layout: map
	PYTHONPATH=$(COMMUNITY)/tech/klayout/python $(PHYS_PYTHON) layout.py
	$(PHYS_PYTHON) macro.py

pv: layout
	bash pv.sh

pex: pv
	$(PHYS_PYTHON) pex.py
	$(PHYS_PYTHON) connectivity.py
	$(PHYS_PYTHON) reduce.py

.PHONY: cosim-pex replay gate-replay evidence package internal-package check-package check-internal collect
cosim-pex: map
	$(PYTHON) wave.py

.PHONY: pvt
pvt: map
	$(PYTHON) pvt.py

REPLAY_DIR ?= internal/evidence
replay:
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s replay_tb -o build/replay.vvp rtl/por_sync.v tests/replay_tb.sv
	$(PYTHON) replay.py $(REPLAY_DIR) build/replay.vvp

gate-replay: synth
	$(IVERILOG) $(IVFLAGS) -g2012 -s replay_tb -o build/replay_gate.vvp build/sync.v tests/replay_tb.sv
	$(PYTHON) replay.py $(REPLAY_DIR) build/replay_gate.vvp

.PHONY: timing mapped-replay integration

timing:
	$(PYTHON) timing.py
	$(IVERILOG) $(IVFLAGS) -g2012 -s sync_tb -o build/mapped.vvp build/cell.v build/sync_ics55.v tests/sync_tb.sv
	$(VVP) build/mapped.vvp

mapped-replay:
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s replay_tb -o build/replay_mapped.vvp $(MAPPED_DIR)/cell.v $(MAPPED_DIR)/sync_ics55.v tests/replay_tb.sv
	$(PYTHON) replay.py $(REPLAY_DIR) build/replay_mapped.vvp
MAPPED_DIR ?= internal/digital

integration: evidence layout schematic
	$(PHYS_PYTHON) integration.py

collect:
	$(PYTHON) package.py collect

evidence:
	$(PYTHON) package.py evidence

package: test
	$(PYTHON) package.py source

internal-package: evidence replay gate-replay mapped-replay
	$(PYTHON) package.py internal

check-package: package
	$(PYTHON) package.py check source

check-internal: package internal-package
	$(PYTHON) package.py check source internal

mc: map
	$(PYTHON) mismatch.py >build/mismatch.log
	$(PYTHON) mismatch.py 100 1001 >build/holdout.log
	cp build/mismatch.log build/mc/summary.txt
	$(PYTHON) -c "print(open('build/mismatch.log').read())"

cosim: layout
	$(PYTHON) wave.py core
PYTHON ?= python3

.PHONY: check detector transient standby behavior report
check: detector transient standby behavior
	$(PYTHON) report.py

detector:
	$(PYTHON) characterize.py

transient:
	$(PYTHON) precision.py

standby:
	$(PYTHON) standby.py

behavior:
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s por_mv_tb -o build/mv.vvp models/ics55_por_precision_mv.sv tests/por_mv_tb.sv
	$(VVP) build/mv.vvp

report:
	$(PYTHON) report.py

.PHONY: rc rc-report
rc:
	$(PYTHON) rc_test.py
	$(PYTHON) rc_metrics.py
	$(PYTHON) rc_check.py

rc-report:
	$(PYTHON) rc_check.py
