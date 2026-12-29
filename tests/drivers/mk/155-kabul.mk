# Kök konak şemsiyesi sürücü alt yapımında bu önkoşulu da yürütür.
ifndef KABUL155_DAHIL
KABUL155_DAHIL := 1
.PHONY: calistir_kabul155
calistir_mmio_mock_test kapi_sinifi_diger: calistir_kabul155
calistir_kabul155:
	@python3 -B -X utf8 tests/kabul156/kapi.py
	@python3 -B -X utf8 tests/kabul156/boz.py
	@python3 -B -X utf8 tests/kabul155/kapi.py
endif
