ifndef KUSUR282_DAHIL
KUSUR282_DAHIL := 1
.PHONY: calistir_kusur282
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kusur282
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kusur282: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -IB -X utf8 tests/kusur282/kapi.py "$<"
else
calistir_kusur282:
	+$(MAKE) -f Makefile -f tests/drivers/mk/282-kusur.mk $@
endif
endif
