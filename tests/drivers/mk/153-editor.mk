ifndef EDITOR153_DAHIL
EDITOR153_DAHIL := 1

# Dil paketinin provasıyla aynı alt yapımdan erişilir.
# Doğrudan: make -f Makefile -f tests/drivers/mk/153-editor.mk calistir_editor153
.PHONY: calistir_editor153
ifdef SURUM143_DAHIL
calistir_surum143: calistir_editor153
endif
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_editor153:
	+$(MAKE) -f Makefile -f tests/drivers/mk/153-editor.mk $@
else
calistir_editor153: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/lsp153/oturum.py
	@python3 -B -X utf8 -m unittest discover -s tests/editor -p paket153_test.py
	@python3 -B -X utf8 tests/lsp153/paket.py
	@if command -v node >/dev/null 2>&1; then \
	    node --check editor/vscode-kemgu/extension.js && node --test tests/lsp153/istemci.test.js; \
	else echo "ATLANDI (Node.js yok): editor153 istemci sinamalari"; fi
endif
endif
