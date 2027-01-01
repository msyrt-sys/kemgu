ifndef TANI269_DAHIL
TANI269_DAHIL := 1
.PHONY: calistir_tani269
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_tani269
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_tani269: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -IB -X utf8 tests/tani269/kapi.py "$<"
else
calistir_tani269:
	+$(MAKE) -f Makefile -f tests/drivers/mk/269-tani.mk $@
endif
endif
