ifndef LIG217_DAHIL
LIG217_DAHIL := 1
.PHONY: calistir_lig217
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig217
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig217: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig217/denetle.py
else
calistir_lig217:
	+$(MAKE) -f Makefile -f tests/drivers/mk/217-lig.mk $@
endif
endif
