# Dalga 142. Geçici sayaçlı derleyici ve ASan değer sınamaları.
ifndef DALGA142_DAHIL
DALGA142_DAHIL := 1
.PHONY: calistir_kucuk142
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kucuk142
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kucuk142:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
calistir_kucuk142: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 test/kucuk142/sinama.py
endif
endif
