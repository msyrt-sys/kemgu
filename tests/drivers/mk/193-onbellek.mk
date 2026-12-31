ifndef ONBELLEK193_DAHIL
ONBELLEK193_DAHIL := 1
.PHONY: calistir_onbellek193
# Sürücü alt yapımında aynı ARM imajını paylaş.
calistir_dalga35_arm_parite: calistir_onbellek193
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Dalga 186 iki fiziksel okumanın toplam baytını alt sınır sayar.
# Değişmeden çalışan bu kapının özel kopyasında önbellek kapalıdır.
calistir_hizos186: private D102_ARM := $(D102_ARM) tests/onbellek193/kapali.py
calistir_onbellek193: private export KEMGU_HIZLANDIRICI := tcg
calistir_onbellek193: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/say115.c
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 -- tests/onbellek193/kapi.py
else
calistir_onbellek193:
	+$(MAKE) -f Makefile -f tests/drivers/mk/193-onbellek.mk $@
endif
endif
