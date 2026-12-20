
.PHONY: dalga49-arsiv _dalga49-arsiv
dalga49-arsiv:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-arsiv

_dalga49-arsiv: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh arsiv-d49

.PHONY: dalga49-arama _dalga49-arama
dalga49-arama:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-arama

_dalga49-arama: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh arama-d49

.PHONY: dalga49-ayarlar _dalga49-ayarlar
test-drivers: dalga49-ayarlar
dalga49-ayarlar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-ayarlar

_dalga49-ayarlar: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh ayar-efi-d49
