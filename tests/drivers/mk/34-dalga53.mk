
.PHONY: dalga53-llvm _dalga53-llvm
test-drivers: dalga53-llvm
dalga53-llvm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga53-llvm

_dalga53-llvm: $(X86_KAHIN_ON)
	@python3 -B tests/qemu/dalga53_llvm.py build/codegen$(EXE) || exit $$?

.PHONY: dalga53-arm _dalga53-arm
test-drivers: dalga53-arm
dalga53-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga53-arm

# Dalga 56 aynı LLVM denetimini --ir ekinden önce de çalıştırır.
.PHONY: _dalga53-arm-llvm _dalga53-arm-ilk
_dalga53-arm: _dalga53-arm-llvm _dalga53-arm-ilk
_dalga53-arm-llvm _dalga53-arm-ilk: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
_dalga53-arm-llvm:
	@python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/disk -- tests/qemu/dalga53_arm_llvm.py build/codegen$(EXE)
_dalga53-arm-ilk:
	@python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/disk -- tests/qemu/dalga53_arm_ilk_acilis.py build/codegen$(EXE)

.PHONY: dalga53-ondalik
test-drivers: dalga53-ondalik
dalga53-ondalik:
	@python3 -B tests/qemu/dalga53_ondalik.py

.PHONY: dalga53-duzenle-ir _dalga53-duzenle-ir
test-drivers: dalga53-duzenle-ir
dalga53-duzenle-ir:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga53-duzenle-ir

_dalga53-duzenle-ir: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_duzenle.py build/codegen$(EXE) --ir || exit $$?

.PHONY: dalga53-ilk-acilis _dalga53-ilk-acilis dalga53-m900 _dalga53-m900
test-drivers: dalga53-ilk-acilis dalga53-m900
dalga53-ilk-acilis dalga53-m900:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga53-ilk-acilis: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga53_ilk_acilis.py build/codegen$(EXE) --bos-hesap || exit $$?

_dalga53-m900: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga53_ilk_acilis.py build/codegen$(EXE) --m900 || exit $$?

.PHONY: dalga53-acilis-olcum _dalga53-acilis-olcum
dalga53-acilis-olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga53-acilis-olcum: $(X86_KAHIN_ON)
	@mkdir -p build/dalga53
	@w=$$(mktemp -d build/dalga53/acilis-XXXXXX); \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga53_ilk_acilis_olcum.py build/codegen$(EXE) "$$w/codegen" || exit $$?
