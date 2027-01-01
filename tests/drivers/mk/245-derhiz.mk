ifndef DERHIZ245_DAHIL
DERHIZ245_DAHIL := 1
.PHONY: calistir_derhiz245
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_derhiz245
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_derhiz245:
	+$(MAKE) -f Makefile -f tests/drivers/mk/245-derhiz.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_derhiz245: $(BUILD)/codegen$(EXE) $(BUILD)/codegen.ll $(BUILD)/kdl_runtime_lto.ll
	@timeout 300 python3 -IB -X utf8 tests/derhiz245/kapi.py
else
calistir_derhiz245:
	@echo "ATLANDI (Linux veya LLVM yok): derhiz245"
endif
endif
endif
