ifndef LIG206_DAHIL
LIG206_DAHIL := 1
.PHONY: calistir_lig206
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig206
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig206: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig206/denetle.py
else
calistir_lig206:
	+$(MAKE) -f Makefile -f tests/drivers/mk/206-lig.mk $@
endif
endif
