ifndef VEKTOR191_DAHIL
VEKTOR191_DAHIL := 1
.PHONY: calistir_vektor191
# Konak şemsiyesi sürücü alt yapımını açar.
calistir_mmio_mock_test: calistir_vektor191
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_vektor191: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/vektor191/kapi.py
else
calistir_vektor191:
	+$(MAKE) -f Makefile -f tests/drivers/mk/191-vektor.mk $@
endif
endif
