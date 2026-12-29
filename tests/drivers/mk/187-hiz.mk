ifndef HIZ187_DAHIL
HIZ187_DAHIL := 1
.PHONY: calistir_hiz187
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_hiz187
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz187: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tests/hiz187/kapi.py
else
calistir_hiz187:
	+$(MAKE) -f Makefile -f tests/drivers/mk/187-hiz.mk $@
endif
endif
