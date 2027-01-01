ifndef ORNEK234_DAHIL
ORNEK234_DAHIL := 1
.PHONY: calistir_ornek234
calistir_mmio_mock_test: calistir_ornek234
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ornek234: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(wildcard ornekler/atolye/* tests/ornek234/*)
	@timeout 300 python3 -B -X utf8 tests/ornek234/kapi.py
else
calistir_ornek234:
	+$(MAKE) -f Makefile -f tests/drivers/mk/234-ornek.mk $@
endif
endif
