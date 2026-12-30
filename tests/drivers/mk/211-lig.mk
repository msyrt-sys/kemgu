ifndef LIG211_DAHIL
LIG211_DAHIL := 1
.PHONY: calistir_lig211
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig211
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig211: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig211/denetle.py
else
calistir_lig211:
	+$(MAKE) -f Makefile -f tests/drivers/mk/211-lig.mk $@
endif
endif
