# Dalga 96 · ayrı ve artımlı derleme: üretilen çok dosyalı programlar dört yolda aynı sonuç, aynı ret.
ifndef DALGA96_DAHIL
DALGA96_DAHIL := 1
D96_ON := $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
D96 := python3 -B -X utf8 tests/birim96

.PHONY: calistir_birim96
test_tumu: calistir_birim96
kapi_sinifi_diger: calistir_birim96
calistir_birim96: $(D96_ON)
# Atlama tarifin İÇİNDE: `ifeq` ile kaldırılan satırları kapsam denetimi (kapi_yuzey) Windows'ta göremiyordu.
	@if [ "$(OS)" = Windows_NT ]; then echo "ATLANDI (Windows: bash sarmalayıcı, SIGKILL): birim96"; exit 0; fi; set -e; \
	$(D96)/kapsam.py; \
	$(D96)/ret.py --is 4; \
	$(D96)/eslik.py --is 4 --kip normal; \
	$(D96)/duzenle.py; \
	$(D96)/kesinti.py; \
	$(D96)/sabotaj.py

# 3.250 geçerli ve 3.250 geçersiz program; ASan ve tahliye ile.
.PHONY: birim96_genis
test_dayaniklilik: birim96_genis
birim96_genis: $(D96_ON)
	@$(D96)/ret.py --genis --is 4
	@$(D96)/duzenle.py --genis
	@$(D96)/eslik.py --genis --is 4
endif
