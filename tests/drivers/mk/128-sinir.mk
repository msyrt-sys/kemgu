# D-1329: derleyicinin sabit sınırlarının iki yanı; büyüme kapısıyla birlikte koşar.
.PHONY: sinir-iki-yan
calistir_buyume124: sinir-iki-yan
sinir-iki-yan: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/derleme/sinir.py $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o "$(CC_ASAN)"
