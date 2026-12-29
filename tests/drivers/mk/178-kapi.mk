ifndef KAPI178_DAHIL
KAPI178_DAHIL := 1
.PHONY: calistir_kapi178
# Sürücü alt yapımını çağıran konak şemsiyesine bağlıdır.
calistir_mmio_mock_test kapi_sinifi_diger: calistir_kapi178
calistir_kapi178:
	@python3 -IB -X utf8 tests/kapi178/kapi.py
	@python3 -IB -X utf8 tests/kapi178/boz.py
endif
