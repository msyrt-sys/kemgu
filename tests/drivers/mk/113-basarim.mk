# Dalga 110 gibi sürücü alt yapımında yüklenir.
ifndef DALGA113_DAHIL
DALGA113_DAHIL := 1
.PHONY: calistir_std113
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_std113
calistir_std113: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tools/derleme/stdlib113.py
	@python3 -B -X utf8 tools/derleme/kapi113.py
	@python3 -B -X utf8 tools/derleme/sayi113.py
	@python3 -B -X utf8 tools/derleme/program113.py
endif
