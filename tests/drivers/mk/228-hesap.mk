ifndef HESAP228_DAHIL
HESAP228_DAHIL := 1
.PHONY: calistir_hesap228
calistir_mmio_mock_test: calistir_hesap228
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hesap228: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/hesap228/kapi.py
else
calistir_hesap228:
	+$(MAKE) -f Makefile -f tests/drivers/mk/228-hesap.mk $@
endif
endif
