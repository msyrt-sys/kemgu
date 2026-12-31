ifndef YAMA221_DAHIL
YAMA221_DAHIL := 1
.PHONY: calistir_yama221
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_yama221
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_yama221: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/yama221/kapi.py
else
calistir_yama221:
	+$(MAKE) -f Makefile -f tests/drivers/mk/221-yama.mk $@
endif
endif
