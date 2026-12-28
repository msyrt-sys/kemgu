# Kök, konak sürücü kapısında Makefile.drivers üzerinden bu tarifi okur.
ifndef DALGA122_DAHIL
DALGA122_DAHIL := 1
.PHONY: calistir_gunluk122
calistir_mmio_mock_test: calistir_gunluk122
kapi_sinifi_derleyici: calistir_gunluk122
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_gunluk122: d84_birim_hazir
else
calistir_gunluk122: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
endif
calistir_gunluk122:
	@python3 -B -X utf8 tools/derleme/gunluk122.py
endif
