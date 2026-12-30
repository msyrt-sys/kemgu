ifndef LIG265_DAHIL
LIG265_DAHIL := 1
.PHONY: calistir_lig265
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig265
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig265: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig265/denetle.py
else
calistir_lig265:
	+$(MAKE) -f Makefile -f tests/drivers/mk/265-lig.mk $@
endif
endif
