ifndef UYGUNLUK239_DAHIL
UYGUNLUK239_DAHIL := 1
.PHONY: calistir_uygunluk239
# Kök yapım bu kapıya konak şemsiyesinin alt yapımından ulaşır.
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_uygunluk239
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_uygunluk239: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(wildcard tests/uygunluk239/*)
	@timeout 300 python3 -B -X utf8 tests/uygunluk239/kapi.py
else
calistir_uygunluk239:
	+$(MAKE) -f Makefile -f tests/drivers/mk/239-uygunluk.mk $@
endif
endif
