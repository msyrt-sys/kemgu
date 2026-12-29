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
