# Sürücü alt yapımında konak şemsiyesi üzerinden çalışır.
.PHONY: calistir_hedef131
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_hedef131
calistir_hedef131: build/kemgu$(EXE)
	@python3 -B -X utf8 tools/kapi/hedef131.py
