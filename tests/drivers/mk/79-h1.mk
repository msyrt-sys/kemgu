ifndef DALGA79_DAHIL
DALGA79_DAHIL := 1
# H1 kara kutu sınamaları
.PHONY: calistir_lsp_kahin
test_tumu: calistir_lsp_kahin
kapi_sinifi_derleyici: calistir_lsp_kahin
calistir_lsp_kahin: $(C_DERLEYICI) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/lsp/kos.py --derleyici "$<"
	@python3 -B -X utf8 tools/lsp/kos.py --derleyici "$(BUILD)/codegen$(EXE)" --self

.PHONY: calistir_rt_kahin
test_tumu: calistir_rt_kahin
kapi_sinifi_derleyici: calistir_rt_kahin
calistir_rt_kahin: $(C_DERLEYICI) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/derleyici/rt_kahin.py --derleyici "$<" --cc $(CC) --nesneler $(filter-out $(BUILD)/wcet.o,$(OBJS)) $(BUILD)/ana.o
	@python3 -B -X utf8 tests/derleyici/rt_kahin.py --derleyici "$(BUILD)/codegen$(EXE)" --self

.PHONY: calistir_cli_kahin
test_tumu: calistir_cli_kahin
kapi_sinifi_derleyici: calistir_cli_kahin
calistir_cli_kahin: $(C_DERLEYICI) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/derleyici/cli_kahin.py --derleyici "$<" --aday "$(BUILD)/codegen$(EXE)"

.PHONY: calistir_altin_denetim
test_tumu: calistir_altin_denetim
kapi_sinifi_derleyici: calistir_altin_denetim
calistir_altin_denetim: $(C_DERLEYICI)
	@python3 -B -X utf8 tools/altin/sina.py --derleyici "$<"

.PHONY: calistir_tohum_prova
test_tumu: calistir_tohum_prova
kapi_sinifi_derleyici: calistir_tohum_prova
calistir_tohum_prova: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/tohum/tohum.py prova
	@python3 -B -X utf8 tools/tohum/tohum.py depo
endif
