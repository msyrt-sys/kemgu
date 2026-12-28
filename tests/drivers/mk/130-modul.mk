# Yalnız geçici derleyici kopyasını ölç. QEMU ve disk imajı gerekmez.
ifndef DALGA130_DAHIL
DALGA130_DAHIL := 1
.PHONY: calistir_modulhiz130
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_modulhiz130
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_modulhiz130:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
calistir_modulhiz130: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 test/modulhiz130/kapi.py
endif
endif
