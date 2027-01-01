ifndef KURULUM244_DAHIL
KURULUM244_DAHIL := 1
.PHONY: calistir_kurulum244 paket244
calistir_mmio_mock_test kapi_sinifi_diger: calistir_kurulum244

ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kurulum244 paket244:
	+$(MAKE) -f Makefile -f tests/drivers/mk/244-kurulum.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_kurulum244 paket244: $(BUILD)/kemgu$(EXE)
paket244:
	@python3 -IB -X utf8 tools/kurulum/paket.py
calistir_kurulum244:
	@timeout 300 python3 -IB -X utf8 tests/kurulum244/kapi.py
else
calistir_kurulum244:
	@echo "ATLANDI: kurulum244 Linux gerektirir"
paket244:
	@echo "Linux gerekli"; exit 1
endif
endif
endif
