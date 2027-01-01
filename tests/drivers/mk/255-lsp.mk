ifndef LSP255_DAHIL
LSP255_DAHIL := 1
.PHONY: calistir_lsp255
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lsp255
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_lsp255:
	+$(MAKE) -f Makefile -f tests/drivers/mk/255-lsp.mk $@
else
ifeq ($(PLATFORM),linux)
calistir_lsp255: $(BUILD)/kemgu$(EXE)
	@timeout 300 python3 -B -X utf8 tests/lsp255/kapi.py
else
calistir_lsp255:
	@echo "ATLANDI: LSP255 kurulum paketi Linux gerektirir"
endif
endif
endif
