ifndef FS251_DAHIL
FS251_DAHIL := 1
.PHONY: calistir_fs251
calistir_dalga35_arm_parite: calistir_fs251
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_fs251: $(BUILD)/kemgu$(EXE) $(BUILD)/bm_a64_start.o $(BUILD)/bm_a64_mmu.o \
        $(wildcard tests/fs251/*) tests/cekirdek207/say207.c tests/aygit238/olc.py
	@timeout 300 python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu -- tests/fs251/kapi.py
else
calistir_fs251:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
