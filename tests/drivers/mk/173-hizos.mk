ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
# Diğer masaüstü kâhinleri gibi seri QMP altında, tek 256 MiB konuk.
calistir_seri_qmp: calistir_hizos173
endif

ifndef HIZOS173_DAHIL
HIZOS173_DAHIL := 1
.PHONY: calistir_hizos173
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hizos173: export KEMGU_ELF_ONBELLEK := 1
calistir_hizos173: export KEMGU_HIZLANDIRICI := tcg
# Kök kaynak grafı alt make tarifine girmediği için girdileri paylaş.
calistir_x86_surucu_seri calistir_hizos173: tests/hizos173/is.kem tests/hizos173/cekirdek.kem.in tests/hizos173/iz.c
calistir_hizos173: $(X86_KAHIN_ON)
	@$(D105_PY) tools/hizos/kapi.py
else
calistir_hizos173:
	+$(MAKE) -f Makefile $@
endif
endif
