ifndef DALGA166_DAHIL
DALGA166_DAHIL := 1
.PHONY: calistir_yol166 dalga166-yol
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_yol166

calistir_yol166: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -B -X utf8 tests/yol166/denetle.py

# Tek konuklu ekran ve FAT deneyi elle çağrılır.
dalga166-yol: $(X86_KAHIN_ON)
	@PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools python3 -B -X utf8 tests/qemu/yol166.py
else
calistir_yol166 dalga166-yol:
	+$(MAKE) -f Makefile $@
endif
endif
