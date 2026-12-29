ifndef HIZ176_DAHIL
HIZ176_DAHIL := 1
.PHONY: calistir_hiz176
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_hiz176
calistir_hiz176: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -IB -X utf8 tests/drivers/hiz176/kapi.py
else
calistir_hiz176:
	+$(MAKE) -f Makefile $@
endif
endif
