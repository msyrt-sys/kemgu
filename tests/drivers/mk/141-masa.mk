ifndef DALGA141_DAHIL
DALGA141_DAHIL := 1
.PHONY: calistir_masa141
calistir_seri_qmp: calistir_masa141
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_masa141:
	+$(MAKE) -f Makefile -f tests/drivers/mk/141-masa.mk $@
else
calistir_masa141: export KEMGU_HIZLANDIRICI := tcg
calistir_masa141: export KEMGU_ELF_ONBELLEK := 1
# Her kâhin ayrı geçici dizin kullanır. PS/2 ve USB aynı betikte kalır.
D141_PARCA := masa141_tus_x86 masa141_ekran masa141_tus_arm masa141_masa
.PHONY: $(D141_PARCA)
calistir_masa141: $(D141_PARCA)
$(D141_PARCA): calistir_kem_os_arm $(D107_ON)
masa141_tus_arm:
	@$(D102_ARM) tests/qemu/tus141.py arm
masa141_tus_x86:
	@$(D105_PY) tests/qemu/tus141.py ps2 usb
masa141_masa:
	@$(D102_ARM) tests/qemu/masa141.py
masa141_ekran:
	@$(D105_PY) tests/qemu/ekran141.py
endif
endif
