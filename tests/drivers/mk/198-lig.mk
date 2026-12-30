ifndef LIG198_DAHIL
LIG198_DAHIL := 1
.PHONY: calistir_lig198
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig198
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig198: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lig198/denetle.py $(D267_TEMEL)
else
calistir_lig198:
	+$(MAKE) -f Makefile -f tests/drivers/mk/198-lig.mk $@
endif
endif
