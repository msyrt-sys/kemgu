# Kök takım konak şemsiyesinden sürücü alt yapımını çağırır.
ifndef TANI136_DAHIL
TANI136_DAHIL := 1
.PHONY: calistir_tani136
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_tani136
calistir_tani136: build/kemgu$(EXE)
	@python3 -B -X utf8 tools/belge/tani136.py selfhost/codegen.kem --derleyici build/kemgu$(EXE)
endif
