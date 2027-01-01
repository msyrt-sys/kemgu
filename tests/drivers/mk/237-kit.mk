ifndef KIT237_DAHIL
KIT237_DAHIL := 1
.PHONY: calistir_kit237
calistir_mmio_mock_test: calistir_kit237
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kit237: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -B -X utf8 tests/kit237/denetle237.py
else
calistir_kit237:
	+$(MAKE) -f Makefile -f tests/drivers/mk/237-kit.mk $@
endif
endif
