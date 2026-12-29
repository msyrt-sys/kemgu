# Konak şemsiyesi bu dosyayı sürücü alt yapımında okur.
ifndef ORTA145_DAHIL
ORTA145_DAHIL := 1
.PHONY: calistir_orta145
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_orta145
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_orta145:
	+$(MAKE) -f Makefile -f tests/drivers/mk/145-orta.mk $@
else
calistir_orta145: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/orta145/kapi.py
endif
endif
