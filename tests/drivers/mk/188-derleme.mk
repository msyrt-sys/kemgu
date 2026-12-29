# Doğrudan çağrı: make -f Makefile -f tests/drivers/mk/188-derleme.mk calistir_derleme188
ifndef DERLEME188_DAHIL
DERLEME188_DAHIL := 1
.PHONY: calistir_derleme188
calistir_mmio_mock_test kapi_sinifi_diger: calistir_derleme188
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_derleme188:
	+$(MAKE) -f Makefile -f tests/drivers/mk/188-derleme.mk $@
else
calistir_derleme188: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@if [ "$$(uname -s)" = Linux ]; then \
	    python3 -IB -X utf8 tests/derleme188/kapi.py; \
	else echo "ATLANDI: derleme188 Linux ve LLVM gerektirir"; fi
endif
endif
