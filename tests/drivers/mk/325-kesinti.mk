# Kurulum, güncelleme ve geri yükleme sırasında tohumlu güç kesintisi (kısa küme).
# Uzun koşu: make kur-kesinti KESINTI325_SECENEK='--adet 200 --tohum 1 --isci 6'
KESINTI325_SECENEK ?=
.PHONY: kur-kesinti _kur-kesinti
test-drivers: kur-kesinti
kur-kesinti:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_kur-kesinti: $(X86_KAHIN_ON)
	@python3 -B tests/drivers/disk/kur_kesinti_qemu.py "build/codegen$(EXE)" $(KESINTI325_SECENEK)
