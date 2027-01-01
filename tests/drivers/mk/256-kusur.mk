ifndef KUSUR256_DAHIL
KUSUR256_DAHIL := 1
.PHONY: calistir_kusur256
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kusur256
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kusur256: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@timeout 300 python3 -IB -X utf8 tests/kusur256/tumu.py "$<"
else
calistir_kusur256:
	+$(MAKE) -f Makefile -f tests/drivers/mk/256-kusur.mk $@
endif
endif
