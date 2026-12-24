
.PHONY: dalga43-profil _dalga43-profil
dalga43-profil:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-profil

_dalga43-profil: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh cizim --profil kapali
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh cizim --profil acik

.PHONY: dalga43-yuk _dalga43-yuk
DALGA43_SURE ?= 14400
DALGA43_ARALIK ?= 300
DALGA43_DURAK ?= 30
ifeq ($(D84_BIRLIKTE),1)
dalga43-yuk: dalga46-kabuk-dort-saat
else
dalga43-yuk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-yuk
endif

_dalga43-yuk: $(X86_KAHIN_ON)
	@DALGA43_SURE="$(DALGA43_SURE)" DALGA43_ARALIK="$(DALGA43_ARALIK)" DALGA43_DURAK="$(DALGA43_DURAK)" \
	  bash tests/drivers/ekran/dalga43_yuk.sh

.PHONY: dalga43-baski _dalga43-baski
dalga43-baski:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-baski

_dalga43-baski: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_surec.sh baski

.PHONY: dalga43-cokme _dalga43-cokme
DALGA43_TEKRAR ?= 100
dalga43-cokme:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-cokme

_dalga43-cokme: $(X86_KAHIN_ON)
	@DALGA43_TEKRAR="$(DALGA43_TEKRAR)" bash tests/drivers/ekran/dalga43_surec.sh cokme

.PHONY: dalga43-ayarlar _dalga43-ayarlar
dalga43-ayarlar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-ayarlar

_dalga43-ayarlar: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh ayarlar

.PHONY: dalga43-oturum _dalga43-oturum
dalga43-oturum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-oturum

_dalga43-oturum: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh oturum

.PHONY: dalga43-cop _dalga43-cop
dalga43-cop:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-cop

_dalga43-cop: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh cop

.PHONY: dalga43-gop _dalga43-gop
test-drivers: dalga43-gop
dalga43-gop:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-gop

_dalga43-gop: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh gop

.PHONY: dalga43-tarayici _dalga43-tarayici
dalga43-tarayici:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-tarayici

_dalga43-tarayici: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh tarayici

.PHONY: dalga43-galeri _dalga43-galeri
dalga43-galeri:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-galeri

_dalga43-galeri: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh galeri

.PHONY: dalga43-gorev _dalga43-gorev
dalga43-gorev:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-gorev

_dalga43-gorev: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh gorev

.PHONY: dalga43-arama _dalga43-arama
dalga43-arama:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-arama

_dalga43-arama: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh arama

.PHONY: dalga43-envanter dalga43-kapilari
dalga43-envanter:
	@python3 -B tools/kapi/surucu_envanteri.py 43

DALGA43_X86_KAPILARI := profil baski cokme ayarlar oturum cop gop tarayici galeri gorev arama etkiler kisayol bildirim kilit

ifeq ($(D84_BIRLIKTE),1)
dalga43-kapilari: dalga43-envanter dalga43-arm $(addprefix dalga43-,$(DALGA43_X86_KAPILARI))
else
dalga43-kapilari: dalga43-envanter
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(addprefix _dalga43-,$(DALGA43_X86_KAPILARI)); \
	else \
	  echo 'ATLANDI (QEMU veya OVMF yok): Dalga 43 masaüstü kapıları'; \
	fi
	+@if command -v qemu-system-aarch64 >/dev/null; then \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-arm; \
	else \
	  echo 'ATLANDI (ARM64 QEMU yok): Dalga 43 RAMFB'; \
	fi

endif
test-drivers: dalga43-kapilari

.PHONY: dalga43-arm _dalga43-arm
dalga43-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-arm

_dalga43-arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@bash tests/drivers/ekran/dalga43_arm.sh

.PHONY: dalga43-kilavuz
D43_KILAVUZ := dalga42-kilavuz dalga43-arm dalga43-ayarlar dalga43-gop dalga43-oturum dalga43-cop \
	dalga43-tarayici dalga43-galeri dalga43-gorev dalga43-arama dalga43-etkiler dalga43-kisayol \
	dalga43-bildirim dalga43-kilit
dalga43-kilavuz: $(D43_KILAVUZ) calistir_dalga28_kilavuz

.PHONY: dalga43-etkiler _dalga43-etkiler
dalga43-etkiler:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-etkiler

_dalga43-etkiler: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh etkiler

.PHONY: dalga43-etki-olcum _dalga43-etki-olcum
dalga43-etki-olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-etki-olcum

_dalga43-etki-olcum: $(X86_KAHIN_ON)
	@mkdir -p build/dalga43
	@export PYTHONDONTWRITEBYTECODE=1; \
	  w=$$(mktemp -d "build/dalga43/etki-olcum-codegen.XXXXXX") || exit $$?; \
	    python3 -B tools/kapi/konak.py x86_64 tests/qemu tools -- tests/qemu/dalga43_etki_olcum.py "$$w" "build/codegen$(EXE)" || exit $$?

.PHONY: dalga43-kisayol _dalga43-kisayol
dalga43-kisayol:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-kisayol

_dalga43-kisayol: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh kisayol

.PHONY: dalga43-bildirim _dalga43-bildirim
dalga43-bildirim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-bildirim

_dalga43-bildirim: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh bildirim-gecmisi

.PHONY: dalga43-kilit _dalga43-kilit
dalga43-kilit:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga43-kilit

_dalga43-kilit: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh kilit
