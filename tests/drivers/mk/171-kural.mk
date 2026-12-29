# Konak şemsiyesi bu tarifi sürücü alt yapımında yükler.
ifndef KURAL171_DAHIL
KURAL171_DAHIL := 1
.PHONY: calistir_kural171
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kural171
calistir_kural171: build/codegen$(EXE) build/kdl_runtime.o
	@python3 -IB -X utf8 tests/kural171/kapi.py
endif
