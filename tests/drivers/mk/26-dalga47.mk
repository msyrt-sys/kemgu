
.PHONY: dalga47-rapor _dalga47-rapor
test-drivers: dalga47-rapor

dalga47-rapor:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-rapor

_dalga47-rapor: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga47_x86.sh rapor

.PHONY: dalga47-nvme _dalga47-nvme
test-drivers: dalga47-nvme

dalga47-nvme:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-nvme

_dalga47-nvme: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga47_x86.sh nvme

.PHONY: dalga47-saglik _dalga47-saglik
test-drivers: dalga47-saglik

dalga47-saglik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-saglik

_dalga47-saglik: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga47_x86.sh saglik

.PHONY: dalga47-saat _dalga47-saat
test-drivers: dalga47-saat

dalga47-saat:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-saat

_dalga47-saat: $(X86_KAHIN_ON)
	@$(call d84_dogrula,tests/drivers/fs/rtc_test.kem)
	@bash tests/drivers/fs/dalga47_x86.sh saat

.PHONY: dalga47-guc _dalga47-guc
test-drivers: dalga47-guc

dalga47-guc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-guc

_dalga47-guc: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga47_x86.sh guc

.PHONY: dalga47-karart _dalga47-karart
test-drivers: dalga47-karart

dalga47-karart:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-karart

_dalga47-karart: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga47_x86.sh karart

.PHONY: dalga47-esp-kopya _dalga47-esp-kopya
test-drivers: dalga47-esp-kopya

dalga47-esp-kopya:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga47-esp-kopya

_dalga47-esp-kopya: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh esp-kopya

.PHONY: dalga47-dayanik _dalga47-dayanik dalga47-dayanik-kisa _dalga47-dayanik-kisa
test-drivers: dalga47-dayanik-kisa

ifeq ($(D84_BIRLIKTE),1)
dalga47-dayanik-kisa: dalga48-dayanik-kisa
dalga47-dayanik:
else
dalga47-dayanik dalga47-dayanik-kisa:
endif
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga47-dayanik: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga47_dayanik.sh

_dalga47-dayanik-kisa: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga47_dayanik.sh --sure 1 --durak 0 --en-az-tur 4
