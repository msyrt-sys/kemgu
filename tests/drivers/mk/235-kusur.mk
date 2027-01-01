ifndef KUSUR235_DAHIL
KUSUR235_DAHIL := 1
.PHONY: calistir_kusur235
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kusur235
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kusur235: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -IB -X utf8 tests/kusur235/kapi.py "$<"
else
calistir_kusur235:
	+$(MAKE) -f Makefile -f tests/drivers/mk/235-kusur.mk $@
endif
endif
