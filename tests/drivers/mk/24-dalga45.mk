
.PHONY: dalga45-klavye _dalga45-klavye
dalga45-klavye:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-klavye
_dalga45-klavye: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh klavye

.PHONY: dalga45-tekrar _dalga45-tekrar
dalga45-tekrar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-tekrar
_dalga45-tekrar: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh tekrar

.PHONY: dalga45-secim _dalga45-secim
dalga45-secim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-secim
_dalga45-secim: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh secim

.PHONY: dalga45-gri-yazi _dalga45-gri-yazi
dalga45-gri-yazi:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-gri-yazi
_dalga45-gri-yazi: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh gri-yazi

.PHONY: dalga45-arayuz _dalga45-arayuz
dalga45-arayuz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-arayuz
_dalga45-arayuz: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh arayuz

test-drivers: dalga45-klavye dalga45-tekrar dalga45-secim dalga45-gri-yazi dalga45-arayuz

.PHONY: dalga45-bellek dalga45-bellek-kisa
ifeq ($(D84_BIRLIKTE),1)
dalga45-bellek: dalga46-kabuk-dort-saat
else
dalga45-bellek:
	+@DALGA43_MASA_SINIR=50000 $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk
endif

dalga45-bellek-kisa:
	+@DALGA43_OLAY_SINIR=420 $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk DALGA43_SURE=155 DALGA43_ARALIK=25 DALGA43_DURAK=0.8

test-drivers: dalga45-bellek-kisa

.PHONY: dalga45-sanal-masa _dalga45-sanal-masa
dalga45-sanal-masa:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-sanal-masa
_dalga45-sanal-masa: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh sanal-masa

test-drivers: dalga45-sanal-masa

.PHONY: dalga45-doseme _dalga45-doseme
dalga45-doseme:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-doseme
_dalga45-doseme: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh doseme

test-drivers: dalga45-doseme

.PHONY: dalga45-pencere-gecisi _dalga45-pencere-gecisi
dalga45-pencere-gecisi:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-pencere-gecisi
_dalga45-pencere-gecisi: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh pencere-gecisi

test-drivers: dalga45-pencere-gecisi

.PHONY: dalga45-takvim-not _dalga45-takvim-not
dalga45-takvim-not:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-takvim-not
_dalga45-takvim-not: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh takvim-not

test-drivers: dalga45-takvim-not

.PHONY: dalga45-saat-alarm _dalga45-saat-alarm
dalga45-saat-alarm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-saat-alarm
_dalga45-saat-alarm: $(X86_KAHIN_ON)
	@$(call d84_dogrula,tests/drivers/ekran/saat_test.kem)
	@bash tests/drivers/ekran/dalga43_masaustu.sh saat-alarm

test-drivers: dalga45-saat-alarm

.PHONY: dalga45-muzik _dalga45-muzik
dalga45-muzik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-muzik
_dalga45-muzik: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh muzik

test-drivers: dalga45-muzik

.PHONY: dalga45-goruntu-alma _dalga45-goruntu-alma
dalga45-goruntu-alma:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-goruntu-alma
_dalga45-goruntu-alma: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh goruntu-alma

test-drivers: dalga45-goruntu-alma

.PHONY: dalga45-pano-gecmis _dalga45-pano-gecmis
dalga45-pano-gecmis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-pano-gecmis
_dalga45-pano-gecmis: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh pano-gecmis

test-drivers: dalga45-pano-gecmis

.PHONY: dalga45-masa-yardim _dalga45-masa-yardim
dalga45-masa-yardim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-masa-yardim
_dalga45-masa-yardim: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh masa-yardim

test-drivers: dalga45-masa-yardim

.PHONY: dalga45-arm _dalga45-arm
dalga45-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-arm
_dalga45-arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@bash tests/drivers/ekran/dalga43_arm.sh arm-turkce

test-drivers: dalga45-arm

.PHONY: dalga45-profil _dalga45-profil
dalga45-profil:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-profil
_dalga45-profil: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh olcekli-profil

test-drivers: dalga45-profil

.PHONY: dalga45-bilimsel-hesap _dalga45-bilimsel-hesap
dalga45-bilimsel-hesap:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-bilimsel-hesap
_dalga45-bilimsel-hesap: $(X86_KAHIN_ON)
	@$(call d84_dogrula,tests/drivers/uygulama/hesap_bilimsel_test.kem)
	@bash tests/drivers/ekran/dalga43_masaustu.sh bilimsel-hesap

test-drivers: dalga45-bilimsel-hesap

.PHONY: dalga45-notlar-markdown _dalga45-notlar-markdown
dalga45-notlar-markdown:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-notlar-markdown
_dalga45-notlar-markdown: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh notlar-markdown

test-drivers: dalga45-notlar-markdown

.PHONY: dalga45-simge-dose _dalga45-simge-dose
dalga45-simge-dose:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-simge-dose
_dalga45-simge-dose: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh simge-dose

test-drivers: dalga45-simge-dose

.PHONY: dalga45-otomatik-tema _dalga45-otomatik-tema
dalga45-otomatik-tema:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga45-otomatik-tema
_dalga45-otomatik-tema: $(X86_KAHIN_ON)
	@$(call d84_dogrula,tests/drivers/uygulama/ayarlar_test.kem)
	@bash tests/drivers/ekran/dalga43_masaustu.sh otomatik-tema

test-drivers: dalga45-otomatik-tema
