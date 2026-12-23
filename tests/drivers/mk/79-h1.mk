ifndef DALGA79_DAHIL
DALGA79_DAHIL := 1
# H1 kara kutu sınamaları
.PHONY: calistir_lsp_kahin
test_tumu: calistir_lsp_kahin
kapi_sinifi_derleyici: calistir_lsp_kahin
calistir_lsp_kahin: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/lsp/kos.py --derleyici "$<"

.PHONY: calistir_rt_kahin
test_tumu: calistir_rt_kahin
kapi_sinifi_derleyici: calistir_rt_kahin
calistir_rt_kahin: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/derleyici/rt_kahin.py --derleyici "$<"

.PHONY: calistir_cli_kahin
test_tumu: calistir_cli_kahin
kapi_sinifi_derleyici: calistir_cli_kahin
calistir_cli_kahin: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/derleyici/cli_kahin.py --derleyici "$<"

.PHONY: calistir_tohum_prova
test_tumu: calistir_tohum_prova
kapi_sinifi_derleyici: calistir_tohum_prova
calistir_tohum_prova: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/tohum/tohum.py prova
	@python3 -B -X utf8 tools/tohum/tohum.py depo
endif
