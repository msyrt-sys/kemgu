ifndef KIT232_DAHIL
KIT232_DAHIL := 1
.PHONY: calistir_kit232
calistir_mmio_mock_test: calistir_kit232
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kit232: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -B -X utf8 tests/kit232/kapi.py
else
calistir_kit232:
	+$(MAKE) -f Makefile -f tests/drivers/mk/232-kit.mk $@
endif
endif
