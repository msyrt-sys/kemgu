# Dil kitabı ve kurulum kapıları
ifndef DALGA77_DAHIL
DALGA77_DAHIL := 1

.PHONY: calistir_kitap
test_tumu: calistir_kitap
kapi_sinifi_diger: calistir_kitap
calistir_kitap: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/belge/ornek_test.py
	@python3 -B -X utf8 tools/belge/ornek_denetle.py $(wildcard belgeler/kitap/*.md) belgeler/KURULUM.md
endif
