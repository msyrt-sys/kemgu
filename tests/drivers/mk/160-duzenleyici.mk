ifndef DUZENLEYICI160_DAHIL
DUZENLEYICI160_DAHIL := 1
.PHONY: calistir_duzenleyici160 calistir_lsp_test
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_duzenleyici160 calistir_lsp_test

# Dalga 82'de kaldırılan ad aynı LSP korpusunu ikinci kez çalıştırmasın.
calistir_lsp_test: calistir_lsp_kahin

calistir_duzenleyici160: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lsp153/paket.py
	@python3 -B -X utf8 tests/lsp160/pencere.py
	@if command -v node >/dev/null 2>&1; then \
	    node --test tests/lsp153/istemci.test.js tests/lsp160/yayin.test.js && python3 -B -X utf8 tests/lsp160/boz.py; \
	else echo "ATLANDI (Node.js yok): duzenleyici160 istemci sinamalari ve bozmalari"; fi
else
calistir_duzenleyici160 calistir_lsp_test:
	+$(MAKE) -f Makefile $@
endif
endif
