ifndef TARAMA287_DAHIL
TARAMA287_DAHIL := 1
.PHONY: calistir_tarama287
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_tarama287
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_tarama287: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard tests/tarama287/*) tests/hiz172/tarama.kem.in tests/hiz172/ana.kem.in
	@timeout 300 python3 -IB -X utf8 tests/tarama287/kapi.py "$<"
else
calistir_tarama287:
	+$(MAKE) -f Makefile -f tests/drivers/mk/287-tarama.mk $@
endif
endif
