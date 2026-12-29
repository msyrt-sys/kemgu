ifndef HIZ195_DAHIL
HIZ195_DAHIL := 1
.PHONY: calistir_hiz195
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_hiz195
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz195: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/hiz195/kapi.py
else
calistir_hiz195:
	+$(MAKE) -f Makefile -f tests/drivers/mk/195-hiz.mk $@
endif
endif
