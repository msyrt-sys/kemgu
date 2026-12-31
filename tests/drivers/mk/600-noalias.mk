ifndef NOALIAS600_DAHIL
NOALIAS600_DAHIL := 1
.PHONY: calistir_noalias600
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_noalias600
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_noalias600: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(wildcard tests/noalias600/*)
	@timeout 120 python3 -B -X utf8 tests/noalias600/kapi.py
else
calistir_noalias600:
	+$(MAKE) -f Makefile -f tests/drivers/mk/600-noalias.mk $@
endif
endif
