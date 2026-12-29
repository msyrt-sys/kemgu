ifndef TAKIM182_DAHIL
TAKIM182_DAHIL := 1
.PHONY: calistir_takim182
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim182
calistir_takim182: | $(BUILD)
	@python3 -B -X utf8 -m unittest discover -s tests/takim182

# İki alt yapım da aynı ARM çekirdeğini yeniden yazıyordu. Üst yapımın
# bütün denetimlerini önce bitir. D84 yalnız komut satırından etkinleşir.
# private ile önkoşulların kendi make çağrılarını değiştirme.
D182_ARM := calistir_x86_surucu_seri calistir_x86_surucu_kabuk
$(D182_ARM): calistir_kem_os_arm
$(D182_ARM): private MAKE := $(MAKE) D84_ARM_HAZIR=1
else
calistir_takim182:
	+$(MAKE) -f Makefile $@
endif
endif

# Yalnız sürücü alt yapımı. Donanım kâhini bağımsızdır, tüm masaüstü
# deneylerinin bitmesini beklemez. Alt yapımın iş sunucusunu koru.
ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
ifndef D182_SERI_DAHIL
D182_SERI_DAHIL := 1
.PHONY: seri182_aygit
calistir_seri_qmp: calistir_surum143 calistir_masa141 calistir_masa139 seri182_aygit
seri182_aygit:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_seri_qmp; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): calistir_seri_qmp'; \
	fi
endif
endif
