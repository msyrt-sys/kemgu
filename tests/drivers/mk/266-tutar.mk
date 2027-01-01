ifndef TUTAR266_DAHIL
TUTAR266_DAHIL := 1
.PHONY: calistir_tutar266
calistir_mmio_mock_test: calistir_tutar266
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_tutar266: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard ornekler/gunluk/*.kem tests/tutar266/*.kem tests/tutar266/*.py) \
        $(wildcard stdlib/*.kem stdlib/temel/*.kem) tests/basvuru260/kosum.py tools/belge/basvuru260.py
	@timeout 300 python3 -B -X utf8 tests/tutar266/kapi.py
else
calistir_tutar266:
	+$(MAKE) -f Makefile -f tests/drivers/mk/266-tutar.mk $@
endif
endif
