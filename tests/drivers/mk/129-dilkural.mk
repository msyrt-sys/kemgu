# Kök yapım, konak deneylerini sürücü alt yapımında yükler.
.PHONY: calistir_dilkural129
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_dilkural129
calistir_dilkural129: build/codegen$(EXE) build/kdl_runtime.o
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: --wrap ve SIGABRT): dilkural129",@python3 -B -X utf8 tools/belge/dilkural129.py)
