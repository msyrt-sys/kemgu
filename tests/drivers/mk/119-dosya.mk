# Sürücü alt yapımında calistir_std113 üzerinden konak kapısına katılır.
.PHONY: dosya119
calistir_std113: dosya119
dosya119: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tools/derleme/dosya119.py
