
DALGA32_X86 ?= ext3
.PHONY: calistir_dalga32_x86 _calistir_dalga32_x86
calistir_dalga32_x86:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga32_x86

_calistir_dalga32_x86: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga32_x86.sh "$(DALGA32_X86)"

DALGA32_ARM ?= medya
.PHONY: calistir_dalga32_arm _calistir_dalga32_arm
calistir_dalga32_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga32_arm

_calistir_dalga32_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga32_arm_$(DALGA32_ARM)_kahin.py
