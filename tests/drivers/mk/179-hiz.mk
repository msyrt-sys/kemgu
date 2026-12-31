# Seri x86 alt yapımı ARM imajını eşzamanlı yeniden üretmemeli.
ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
calistir_seri_qmp: calistir_hiz179
endif
ifndef HIZ179_DAHIL
HIZ179_DAHIL := 1
.PHONY: calistir_hiz179 hiz179_konak hiz179_arm
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz179: hiz179_konak
# Tek başına çağrıda her iki mimariyi sına. Takımda ARM işi ARM kapısında.
ifneq ($(MAKECMDGOALS),calistir_seri_qmp)
calistir_hiz179: hiz179_arm
endif
# 173 ile aynı QEMU oturumunda say. Alt make önkoşulu tek kez çalıştırır.
hiz179_konak: calistir_hizos173 $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o $(wildcard tests/drivers/hiz179/*.kem.in)
	@python3 -IB -X utf8 tools/hizos/kare179.py
calistir_arm_smp_surec: hiz179_arm
hiz179_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tools/hizos/arm179.py
else
calistir_hiz179 hiz179_konak hiz179_arm:
	+$(MAKE) -f Makefile $@
endif
endif
