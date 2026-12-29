# Konak şemsiyesi bu tarifi sürücü alt yapımında yükler.
ifndef KURAL171_DAHIL
KURAL171_DAHIL := 1
.PHONY: calistir_kural171
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kural171
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kural171:
	+$(MAKE) -f Makefile -f tests/drivers/mk/171-kural.mk $@
else
calistir_kural171: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -IB -X utf8 tests/kural171/kapi.py
endif
endif
