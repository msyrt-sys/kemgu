# H1 kara kutu sınamaları
.PHONY: calistir_lsp_kahin
test_tumu: calistir_lsp_kahin
kapi_sinifi_derleyici: calistir_lsp_kahin
calistir_lsp_kahin: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tools/lsp/kos.py --derleyici "$<"

.PHONY: calistir_rt_kahin
test_tumu: calistir_rt_kahin
kapi_sinifi_derleyici: calistir_rt_kahin
calistir_rt_kahin: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tests/derleyici/rt_kahin.py --derleyici "$<" --cc $(CC) --nesneler $(filter-out $(BUILD)/wcet.o,$(OBJS)) $(BUILD)/ana.o

.PHONY: calistir_cli_kahin
test_tumu: calistir_cli_kahin
kapi_sinifi_derleyici: calistir_cli_kahin
calistir_cli_kahin: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/derleyici/cli_kahin.py --derleyici "$<" --aday "$(BUILD)/codegen$(EXE)"
