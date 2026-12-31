ifndef ONARIM181_DAHIL
ONARIM181_DAHIL := 1
.PHONY: calistir_onarim181
calistir_mmio_mock_test kapi_sinifi_diger: calistir_onarim181
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_onarim181: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -IB -X utf8 tests/drivers/onarim181/kapi.py
else
calistir_onarim181:
	+$(MAKE) -f Makefile -f tests/drivers/mk/181-onarim.mk $@
endif
endif
