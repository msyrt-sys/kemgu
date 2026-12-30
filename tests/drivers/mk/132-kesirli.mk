# Dalga 132. Konak ve QEMU önkoşullarını ayrı şemsiyeler sağlar.
.PHONY: calistir_kesirli132 calistir_kesirli132_qemu kesirli132-kanit
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kesirli132
calistir_kesirli132: build/kemgu$(EXE)
ifeq ($(OS),Windows_NT)
	@echo "ATLANDI: kesirli132 konak C kahini Linux gerektirir"
else
calistir_kesirli132: konak267-uzun132 konak267-asan132
.PHONY: konak267-uzun132 konak267-asan132
konak267-uzun132 konak267-asan132: build/kemgu$(EXE)
konak267-uzun132:
	@python3 -B -X utf8 test/kesirli132/eslik.py --uzun
konak267-asan132:
	@python3 -B -X utf8 test/kesirli132/eslik.py --asan
endif

kesirli132-kanit: build/kemgu$(EXE)
	@python3 -B -X utf8 test/kesirli132/bozma.py

# Kök şemsiyesi ARM çekirdeğini hazırladıysa D84_ARM_HAZIR yeniden yapımı önler.
calistir_dalga35_arm_parite kapi_sinifi_arm-qemu: calistir_kesirli132_qemu
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kesirli132_qemu:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
ifneq ($(shell command -v qemu-system-aarch64 2>/dev/null),)
ifneq ($(shell command -v qemu-system-x86_64 2>/dev/null),)
ifneq ($(wildcard /usr/share/OVMF/OVMF_CODE_4M.fd),)
KESIRLI132_ON := $(X86_KAHIN_ON) calistir_kem_os_arm build/kdl_runtime.o
endif
endif
endif
calistir_kesirli132_qemu: $(KESIRLI132_ON)
ifneq ($(KESIRLI132_ON),)
	@python3 -B -X utf8 tests/qemu/kesirli132.py
	@python3 -B -X utf8 tests/qemu/rastgele132.py
	@python3 -B -X utf8 tools/kapi/konak.py konak tests/qemu tools -- tests/qemu/uygulama132.py
else
	@echo "ATLANDI: kesirli132 iki QEMU ve OVMF gerektirir"
endif
endif
