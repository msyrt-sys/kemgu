ifndef LIG215_DAHIL
LIG215_DAHIL := 1
.PHONY: calistir_lig215
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig215
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig215: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig215/denetle.py
else
calistir_lig215:
	+$(MAKE) -f Makefile -f tests/drivers/mk/215-lig.mk $@
endif
endif
