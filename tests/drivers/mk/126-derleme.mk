# Konak şemsiyesinden kısa takıma girer. Sayaçlar yalnız geçici IR'a yazılır.
ifndef DALGA126_DAHIL
DALGA126_DAHIL := 1
.PHONY: calistir_buyume124
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_buyume124
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_buyume124:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
calistir_buyume124: $(BUILD)/codegen.ll $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 test/buyume124/kapi.py $(BUILD)/codegen.ll
endif
endif
