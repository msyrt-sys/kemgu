ifndef LIG225_DAHIL
LIG225_DAHIL := 1
.PHONY: calistir_lig225
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig225
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig225: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig225/denetle.py
else
calistir_lig225:
	+$(MAKE) -f Makefile -f tests/drivers/mk/225-lig.mk $@
endif
endif
