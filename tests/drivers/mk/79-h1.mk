# H1 kara kutu sınamaları
.PHONY: calistir_lsp_kahin
test_tumu: calistir_lsp_kahin
kapi_sinifi_derleyici: calistir_lsp_kahin
calistir_lsp_kahin: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tools/lsp/kos.py --derleyici "$<"
