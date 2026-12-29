ifndef DALGA139_DAHIL
DALGA139_DAHIL := 1
.PHONY: calistir_masa139 olc_masa139
calistir_seri_qmp: calistir_masa139
# Saatlik ölçüm yalnız dayanıklılık sınıfında ve doğrudan çağrıda.
test_dayaniklilik: olc_masa139
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_masa139 olc_masa139:
	+$(MAKE) -f Makefile -f tests/drivers/mk/139-masa.mk $@
else
calistir_masa139 olc_masa139: export KEMGU_ELF_ONBELLEK := 1
calistir_masa139: calistir_kem_os_arm $(D107_ON) $(BUILD)/kdl_runtime_mmio.o
	@python3 -B tests/drivers/masa139/palet.py
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/masa139/alan.kem.in
	@$(D102_ARM) tests/qemu/tik139.py
	@$(D102_ARM) tests/qemu/arm120_139.py
	@$(D102_ARM) tests/qemu/butce139.py
	@$(D105_PY) tests/qemu/ekran139.py
olc_masa139: calistir_kem_os_arm $(D107_ON)
	@$(D102_ARM) tests/qemu/oturum139.py
endif
endif
