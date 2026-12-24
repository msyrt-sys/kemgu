
.PHONY: test-dalga62 dalga62-konak dalga62-qemu _dalga62-qemu
test-drivers: test-dalga62
test-dalga62: dalga62-konak dalga62-qemu
dalga62-konak:
	@python3 -B tools/kapi/guvensiz.py --derleyici build/codegen
	@$(call d84_dogrula,tests/drivers/uygulama/t4_*_test.kem)
	@python3 -B tests/drivers/tarayici/envanter.py
	@python3 -B tests/drivers/tarayici/belge.py

DALGA62_KIP ?= ayrinti gecmis yuzer odak yon kodlama onar sade olcek hedef kayit secim gorunum kod liste tablo kat
ifeq ($(origin DALGA62_KIP),file)
dalga62-qemu: dalga62-duzen dalga62-etkilesim dalga62-belge
else
dalga62-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
endif
_dalga62-qemu: $(X86_KAHIN_ON)
	@for kip in $(DALGA62_KIP); do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga62.py build/codegen$(EXE) $$kip $(DALGA62_ORNEK) || exit $$?; done

.PHONY: dalga62-olcum
test-dalga62: dalga62-olcum
dalga62-olcum:
	@python3 -B tests/drivers/tarayici/olcum_t4.py

# İki TCG yük konuğuyla yürütülebilecek bağımsız ekran grupları.
.PHONY: dalga62-duzen dalga62-etkilesim dalga62-belge
dalga62-duzen:
	+$(MAKE) -f tests/drivers/Makefile.drivers dalga62-qemu DALGA62_KIP="tablo kat liste kod gorunum"
dalga62-etkilesim:
	+$(MAKE) -f tests/drivers/Makefile.drivers dalga62-qemu DALGA62_KIP="secim kayit hedef olcek sade"
dalga62-belge:
	+$(MAKE) -f tests/drivers/Makefile.drivers dalga62-qemu DALGA62_KIP="ayrinti gecmis yuzer onar kodlama yon odak"
