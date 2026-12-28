# Dalga 138. Konak derleyicisi, disk ve QEMU gerekmez.
ifndef DALGA138_DAHIL
DALGA138_DAHIL := 1
.PHONY: calistir_yukleyici138
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_yukleyici138
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_yukleyici138:
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
calistir_yukleyici138: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 test/yukleyici138/sinama.py
endif
endif
