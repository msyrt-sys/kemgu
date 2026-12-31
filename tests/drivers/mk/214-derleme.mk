ifndef DERLEME214_DAHIL
DERLEME214_DAHIL := 1
.PHONY: calistir_derleme214
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_derleme214
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_derleme214:
	+$(MAKE) -f Makefile -f tests/drivers/mk/214-derleme.mk $@
else
calistir_derleme214: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@DER214="$<" python3 -IB -X utf8 tests/derleme214/kapi.py
endif
endif
