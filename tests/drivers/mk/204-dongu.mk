ifndef DONGU204_DAHIL
DONGU204_DAHIL := 1
.PHONY: calistir_dongu204
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_dongu204
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dongu204: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/dongu204/denetle.py
else
calistir_dongu204:
	+$(MAKE) -f Makefile -f tests/drivers/mk/204-dongu.mk $@
endif
endif
