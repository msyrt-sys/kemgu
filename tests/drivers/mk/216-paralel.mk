ifndef PARALEL216_DAHIL
PARALEL216_DAHIL := 1
.PHONY: calistir_paralel216
calistir_mmio_mock_test: calistir_paralel216
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_paralel216: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/paralel216/kapi.py
else
calistir_paralel216:
	+$(MAKE) -f Makefile -f tests/drivers/mk/216-paralel.mk $@
endif
endif
