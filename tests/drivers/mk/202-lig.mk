ifndef LIG202_DAHIL
LIG202_DAHIL := 1
.PHONY: calistir_lig202
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig202
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig202: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig202/denetle.py $(D267_TEMEL)
else
calistir_lig202:
	+$(MAKE) -f Makefile -f tests/drivers/mk/202-lig.mk $@
endif
endif
