ifndef VEKTOR194_DAHIL
VEKTOR194_DAHIL := 1
.PHONY: calistir_vektor194
calistir_mmio_mock_test: calistir_vektor194
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
ifndef VEKTOR191_DAHIL
include tests/drivers/mk/191-vektor.mk
endif
# Matris ve taramalar iki hedef birlikte istendiginde de bir kez kosar.
calistir_vektor194: calistir_vektor191 $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/vektor194/sinama.py
else
calistir_vektor194:
	+$(MAKE) -f Makefile -f tests/drivers/mk/194-vektor.mk $@
endif
endif
