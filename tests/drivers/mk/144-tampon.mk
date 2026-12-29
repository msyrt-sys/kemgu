# Takımda `calistir_x86_surucu_kabuk` koşar (110-mk-takim.mk).
# Dalga 144: masaüstü açıkken çocuk program ve disk işi çekirdekte bellek biriktirmez. Kısa: x86_64, 100 iş. Uzun: iki mimari, 500 iş.
ifndef DALGA144_DAHIL
DALGA144_DAHIL := 1
.PHONY: calistir_tampon144 calistir_tampon144_uzun
dalga41-uzun: calistir_tampon144_uzun
D144_KOS := $(D102_KONAK) konak $(D102_YOLLAR) tests/drivers/omur140 tests/drivers/tampon144 -- tests/drivers/tampon144/olc.py
calistir_tampon144 calistir_tampon144_uzun: export KEMGU_ELF_ONBELLEK := 1
calistir_tampon144 calistir_tampon144_uzun: calistir_kem_os_arm $(X86_KAHIN_ON) tests/drivers/tampon144/is.kem.in
calistir_tampon144:
	@$(D144_KOS) x86_64
calistir_tampon144_uzun:
	@$(D144_KOS) x86_64 --adet 500
	@$(D144_KOS) aarch64 --adet 500
endif
