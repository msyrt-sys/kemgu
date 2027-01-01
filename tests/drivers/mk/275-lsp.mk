ifndef LSP275_DAHIL
LSP275_DAHIL := 1
.PHONY: calistir_lsp275
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lsp275
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lsp275:
	+$(MAKE) -f Makefile -f tests/drivers/mk/275-lsp.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_lsp275: $(BUILD)/kemgu$(EXE)
	@timeout 300 python3 -IB -X utf8 tests/lsp275/kapi.py
else
calistir_lsp275:
	@echo "ATLANDI: LSP275 kurulum paketi ve RSS icin Linux gerekir"
endif
endif
endif
