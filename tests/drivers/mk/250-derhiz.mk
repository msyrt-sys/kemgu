ifndef DERHIZ250_DAHIL
DERHIZ250_DAHIL := 1
.PHONY: calistir_derhiz250
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_derhiz250
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_derhiz250:
	+$(MAKE) -f Makefile -f tests/drivers/mk/250-derhiz.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_derhiz250: $(KURUCU) $(BUILD)/codegen$(EXE) $(BUILD)/codegen.ll $(BUILD)/kdl_runtime_lto.ll
	@timeout 240 python3 -IB -X utf8 tests/derhiz250/kapi.py
else
calistir_derhiz250:
	@echo "ATLANDI (Linux veya LLVM yok): derhiz250"
endif
endif
endif
