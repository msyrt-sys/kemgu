# Kök konak şemsiyesi bu dosyayı sürücü alt yapımında yükler.
ifndef GRAMER150_DAHIL
GRAMER150_DAHIL := 1
.PHONY: calistir_gramer150
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_gramer150
calistir_gramer150: build/codegen$(EXE)
	@python3 -B -X utf8 tests/belge/gramer150.py
endif
