ifndef LIG680_DAHIL
LIG680_DAHIL := 1
.PHONY: calistir_lig680
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig680
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig680: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig680/denetle.py
else
calistir_lig680:
	+$(MAKE) -f Makefile -f tests/drivers/mk/680-lig.mk $@
endif
endif
