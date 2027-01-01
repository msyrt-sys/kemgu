ifndef KIT246_DAHIL
KIT246_DAHIL := 1
.PHONY: calistir_kit246
calistir_mmio_mock_test: calistir_kit246
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kit246: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -B -X utf8 tests/kit246/denetle246.py
else
calistir_kit246:
	+$(MAKE) -f Makefile -f tests/drivers/mk/246-kit.mk $@
endif
endif
