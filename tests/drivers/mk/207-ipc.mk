ifndef IPC207_DAHIL
IPC207_DAHIL := 1
.PHONY: calistir_ipc207
calistir_dalga35_arm_parite: calistir_ipc207
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ipc207: private export KEMGU_HIZLANDIRICI := tcg
calistir_ipc207: private export KEMGU_ELF_ONBELLEK := 1
calistir_ipc207: $(X86_KAHIN_ON) $(wildcard tests/cekirdek207/*) tests/cekirdek200/olc200.py tests/onbellek197/imaj197.py tests/ag196/olcum.py
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/cekirdek207/kapi207.py
else
calistir_ipc207:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
