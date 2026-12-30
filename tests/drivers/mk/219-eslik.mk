ifndef ESLIK219_DAHIL
ESLIK219_DAHIL := 1
.PHONY: calistir_eslik219
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_eslik219
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_eslik219: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/eslik219/kapi.py
else
calistir_eslik219:
	+$(MAKE) -f Makefile -f tests/drivers/mk/219-eslik.mk $@
endif
endif
