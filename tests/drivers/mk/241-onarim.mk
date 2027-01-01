ifndef ONARIM241_DAHIL
ONARIM241_DAHIL := 1
.PHONY: calistir_onarim241
calistir_mmio_mock_test kapi_sinifi_diger: calistir_onarim241
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_onarim241: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@timeout 300 sh -ec 'python3 -IB -X utf8 tests/onarim241/kapi.py; python3 -IB -X utf8 tests/onarim241/hiz.py'
else
calistir_onarim241:
	+$(MAKE) -f Makefile -f tests/drivers/mk/241-onarim.mk $@
endif
endif
