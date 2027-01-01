ifndef KITHIZ286_DAHIL
KITHIZ286_DAHIL := 1
.PHONY: calistir_kithiz286
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kithiz286
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kithiz286: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard tests/kithiz286/*) $(wildcard stdlib/*.kem stdlib/temel/*.kem)
	@timeout 300 python3 -B -X utf8 tests/kithiz286/kapi.py
else
calistir_kithiz286:
	+$(MAKE) -f Makefile -f tests/drivers/mk/286-kithiz.mk $@
endif
endif
