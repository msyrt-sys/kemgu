
.PHONY: dalga50-oturum _dalga50-oturum
test-drivers: dalga50-oturum
dalga50-oturum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga50-oturum: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh oturum-d50

.PHONY: dalga50-oturum-tercih _dalga50-oturum-tercih
test-drivers: dalga50-oturum-tercih
dalga50-oturum-tercih:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga50-oturum-tercih: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh oturum-tercih-d50

.PHONY: dalga50-izin _dalga50-izin
test-drivers: dalga50-izin
dalga50-izin:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga50-izin: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga31_x86.sh izin
	@bash tests/drivers/dalga31_x86.sh yonetici
