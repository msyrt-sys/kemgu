ifndef X86ILKEL253_DAHIL
X86ILKEL253_DAHIL := 1
.PHONY: calistir_x86ilkel253
calistir_seri_qmp: calistir_x86ilkel253
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_x86ilkel253: private export KEMGU_HIZLANDIRICI := tcg
calistir_x86ilkel253: $(BUILD)/kemgu$(EXE) $(wildcard tests/x86ilkel253/*) \
        runtime/mimari/x86_64/kem_mmu_hw.kem runtime/mimari/x86_64/kem_gc_yurut.kem \
        runtime/mimari/x86_64/kem_bellek_harita.kem runtime/mimari/x86_64/kem_surec_hw.kem \
        boot/start_x86_64.S linker/bare-metal-x86_64.ld
	@timeout 300 python3 -B -X utf8 tools/kapi/konak.py yalniz:x86_64 -- tests/x86ilkel253/kapi.py
else
calistir_x86ilkel253:
	+$(MAKE) -f Makefile -f tests/drivers/mk/253-x86ilkel.mk $@
endif
endif
