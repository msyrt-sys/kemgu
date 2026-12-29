ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
calistir_seri_qmp: calistir_hiz179
endif
ifndef HIZ179_DAHIL
HIZ179_DAHIL := 1
.PHONY: calistir_hiz179
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# 173 ile aynı QEMU oturumunda say. Alt make önkoşulu tek kez çalıştırır.
calistir_hiz179: calistir_hizos173 $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o tests/drivers/hiz179/kare.kem.in
	@python3 -IB -X utf8 tools/hizos/kare179.py
else
calistir_hiz179:
	+$(MAKE) -f Makefile $@
endif
endif
