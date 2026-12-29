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
calistir_masa141: calistir_kem_os_arm $(D107_ON)
	@$(D102_ARM) tests/qemu/tus141.py arm
	@$(D105_PY) tests/qemu/tus141.py ps2 usb
	@$(D102_ARM) tests/qemu/masa141.py
	@$(D105_PY) tests/qemu/ekran141.py
endif
endif
