ifndef PAKET263_DAHIL
PAKET263_DAHIL := 1
.PHONY: paket263 yinele263 calistir_paket263
calistir_mmio_mock_test kapi_sinifi_diger: calistir_paket263

ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
paket263 yinele263 calistir_paket263:
	+$(MAKE) -f Makefile -f tests/drivers/mk/263-paket.mk $@
else
ifeq ($(PLATFORM),linux)
paket263 yinele263 calistir_paket263: $(BUILD)/kemgu$(EXE)
paket263:
	@python3 -IB -X utf8 tools/kurulum/imaj.py
yinele263:
	@python3 -IB -X utf8 tests/paket263/ayni.py
calistir_paket263:
	@timeout 60 python3 -IB -X utf8 tests/paket263/kapi.py
else
calistir_paket263:
	@echo "ATLANDI: paket263 Linux gerektirir"
paket263 yinele263:
	@echo "Linux gerekli"; exit 1
endif
endif
endif
