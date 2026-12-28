# Soru programları da 129'un cümle denetimiyle birlikte koşar.
ifneq ($(OS),Windows_NT)
.PHONY: dilkural134_ornekleri
calistir_dilkural129: dilkural134_ornekleri
dilkural134_ornekleri: build/codegen$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tools/belge/dilkural134.py
endif
