ifndef DERHIZ277_DAHIL
DERHIZ277_DAHIL := 1
.PHONY: calistir_derhiz277
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_derhiz277
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_derhiz277:
	+$(MAKE) -f Makefile -f tests/drivers/mk/277-derhiz.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_derhiz277: $(BUILD)/codegen$(EXE) $(BUILD)/codegen.ll $(BUILD)/kdl_runtime_lto.ll
	@timeout 300 python3 -IB -X utf8 tests/derhiz277/kapi.py
else
calistir_derhiz277:
	@echo "ATLANDI (Linux veya LLVM yok): derhiz277"
endif
endif
endif
