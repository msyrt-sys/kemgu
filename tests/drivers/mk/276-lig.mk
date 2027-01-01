ifndef LIG276_DAHIL
LIG276_DAHIL := 1
.PHONY: calistir_lig276
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig276
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lig276: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -IB -X utf8 tests/lig276/kapi.py "$<"
else
calistir_lig276:
	+$(MAKE) -f Makefile -f tests/drivers/mk/276-lig.mk $@
endif
endif
