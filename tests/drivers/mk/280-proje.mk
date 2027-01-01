ifndef PROJE280_DAHIL
PROJE280_DAHIL := 1
.PHONY: calistir_proje280
calistir_mmio_mock_test kapi_sinifi_diger: calistir_proje280
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_proje280:
	+$(MAKE) -f Makefile -f tests/drivers/mk/280-proje.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_proje280: $(BUILD)/kemgu$(EXE) belgeler/Ilk_Proje.md tests/surum143/yalit.c \
        tools/kurulum/paket.py $(wildcard tests/proje280/*.py)
	@timeout 300 python3 -IB -X utf8 tests/proje280/kapi.py
else
calistir_proje280:
	@echo "ATLANDI: proje280 Linux ve Landlock gerektirir"
endif
endif
endif
