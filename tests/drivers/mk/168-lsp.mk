ifndef LSP168_DAHIL
LSP168_DAHIL := 1
.PHONY: calistir_lsp168 calistir_lsp168_uzun
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_lsp168
test_dayaniklilik: calistir_lsp168_uzun
calistir_lsp168 calistir_lsp168_uzun: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tests/lsp168/kapi.py "$<" $(if $(filter calistir_lsp168_uzun,$@),--uzun)
else
calistir_lsp168 calistir_lsp168_uzun:
	+$(MAKE) -f Makefile $@
endif
endif
