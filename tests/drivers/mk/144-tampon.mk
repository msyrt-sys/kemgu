# Dalga 144: masaüstü açıkken çocuk program ve disk işi çekirdekte bellek biriktirmez. Kısa: x86_64, 100 iş. Uzun: iki mimari, 500 iş.
ifndef DALGA144_DAHIL
DALGA144_DAHIL := 1
.PHONY: calistir_tampon144 calistir_tampon144_uzun
test_tumu: calistir_tampon144
kapi_sinifi_x86-qemu: calistir_tampon144
test_dayaniklilik: calistir_tampon144_uzun
kapi_sinifi_uzun-x86-qemu: calistir_tampon144_uzun
D144_KOS := $(D102_KONAK) konak $(D102_YOLLAR) tests/drivers/omur140 tests/drivers/tampon144 -- tests/drivers/tampon144/olc.py
calistir_tampon144 calistir_tampon144_uzun: export KEMGU_ELF_ONBELLEK := 1
calistir_tampon144 calistir_tampon144_uzun: calistir_kem_os_arm $(X86_KAHIN_ON) tests/drivers/tampon144/is.kem.in
calistir_tampon144:
	@$(D144_KOS) x86_64
calistir_tampon144_uzun:
	@$(D144_KOS) x86_64 --adet 500
	@$(D144_KOS) aarch64 --adet 500
endif
