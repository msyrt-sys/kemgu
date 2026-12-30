ifndef BASVURU260_DAHIL
BASVURU260_DAHIL := 1
.PHONY: calistir_basvuru260
calistir_mmio_mock_test: calistir_basvuru260
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_basvuru260: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard tools/belge/*260.py tests/basvuru260/*.py belgeler/kitaplik/*) \
        $(wildcard stdlib/*.kem stdlib/*/*.kem stdlib/*/*/*.kem) \
        tools/belge/sozlesme.tsv docs/drivers/codex260_belgeler.tsv
	@timeout 60 python3 -B -X utf8 tests/basvuru260/kapi.py
else
calistir_basvuru260:
	+$(MAKE) -f Makefile -f tests/drivers/mk/260-basvuru.mk $@
endif
endif
