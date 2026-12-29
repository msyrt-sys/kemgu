# Kök dosyayı değiştirmeden sürücü alt yapımının konak deneylerine katılır.
# make -f Makefile -f tests/drivers/mk/172-hiz.mk calistir_hiz172
ifndef HIZ172_DAHIL
HIZ172_DAHIL := 1
.PHONY: calistir_hiz172
calistir_mmio_mock_test: calistir_hiz172
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz172:
	+$(MAKE) -f Makefile -f tests/drivers/mk/172-hiz.mk $@
else
calistir_hiz172: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/hiz/test_kapi.py
	@if [ "$$(uname -s)" = Linux ]; then \
	    python3 -B -X utf8 tools/hiz/kapi.py; \
	else echo "ATLANDI: hiz172 Linux wait4 ve CPU sabitleme gerektirir"; fi
endif
endif
