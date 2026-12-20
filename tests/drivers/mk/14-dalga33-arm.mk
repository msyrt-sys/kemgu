
DALGA33_ARM ?= io
.PHONY: calistir_dalga33_arm _calistir_dalga33_arm
calistir_dalga33_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga33_arm

_calistir_dalga33_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONPATH=tests/qemu:tools PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/dalga33_arm_$(DALGA33_ARM)_kahin.py
