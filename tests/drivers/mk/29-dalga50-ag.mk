
.PHONY: dalga50-ag-ayar _dalga50-ag-ayar
test-drivers: dalga50-ag-ayar
dalga50-ag-ayar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga50-ag-ayar: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh ag-ayar-d50

.PHONY: dalga50-ag-durum _dalga50-ag-durum
test-drivers: dalga50-ag-durum
dalga50-ag-durum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga50-ag-durum: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh ag-durum-d50
