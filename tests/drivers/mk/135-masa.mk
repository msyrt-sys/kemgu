# 98-girdi gibi kök takımın sürücü alt make'i üzerinden erişilir.
ifndef DALGA135_DAHIL
DALGA135_DAHIL := 1
.PHONY: calistir_masa135 olc_masa135
calistir_seri_qmp: calistir_masa135
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_masa135 olc_masa135:
	+$(MAKE) -f Makefile -f tests/drivers/mk/135-masa.mk $@
else
calistir_masa135 olc_masa135: export KEMGU_ELF_ONBELLEK := 1
calistir_masa135: $(D107_ON) $(BUILD)/kdl_runtime_mmio.o
	@python3 -B tests/qemu/izgara135.py
	@$(D105_PY) tests/qemu/ekran135.py
olc_masa135: calistir_kem_os_arm $(D107_ON)
	@$(D102_ARM) tests/qemu/kenar135.py
	@$(D102_ARM) tests/qemu/cizim135.py
endif
endif
