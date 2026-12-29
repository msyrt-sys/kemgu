ifndef KAPANIS201_DAHIL
KAPANIS201_DAHIL := 1
.PHONY: calistir_kapanis201
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_kapanis201
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kapanis201: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/kapanis201/denetle201.py
else
calistir_kapanis201:
	+$(MAKE) -f Makefile -f tests/drivers/mk/201-kapanis.mk $@
endif
endif
