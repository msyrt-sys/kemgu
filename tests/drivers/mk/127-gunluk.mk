ifndef DALGA127_DAHIL
DALGA127_DAHIL := 1
.PHONY: calistir_gunluk_konak127
test_tumu: calistir_gunluk_konak127
kapi_sinifi_diger: calistir_gunluk_konak127
calistir_gunluk_konak127: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -B -X utf8 tests/drivers/gunluk127/konak.py
endif
