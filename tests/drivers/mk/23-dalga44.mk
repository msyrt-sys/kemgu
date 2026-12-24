
.PHONY: dalga44-hda _dalga44-hda
test-drivers: dalga44-hda

dalga44-hda:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-hda

_dalga44-hda: $(X86_KAHIN_ON)
	@bash tests/drivers/ses/dalga44_hda.sh

.PHONY: dalga44-pcm _dalga44-pcm
test-drivers: dalga44-pcm

dalga44-pcm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-pcm

_dalga44-pcm: $(X86_KAHIN_ON)
	@bash tests/drivers/ses/dalga44_hda.sh pcm

.PHONY: dalga44-masa-ses _dalga44-masa-ses
test-drivers: dalga44-masa-ses

dalga44-masa-ses:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-masa-ses

_dalga44-masa-ses: $(X86_KAHIN_ON)
	@bash tests/drivers/ses/dalga44_masa_ses.sh

.PHONY: dalga44-e1000e dalga44-igb dalga44-intel-onkosul
test-drivers: dalga44-e1000e dalga44-igb

# İki model aynı codegen.ll dosyasını kullanır. Önce ortak derlemeyi bitir.
ifdef X86_KAHIN_ON
dalga44-intel-onkosul: $(X86_KAHIN_ON)
	@test -x build/codegen$(EXE)
else
dalga44-intel-onkosul:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif

dalga44-e1000e: dalga44-intel-onkosul
dalga44-igb: dalga44-intel-onkosul

dalga44-e1000e dalga44-igb:
	@bash tests/drivers/ag/dalga44_intel.sh $(patsubst dalga44-%,%,$@)

.PHONY: dalga44-ag-bag _dalga44-ag-bag
test-drivers: dalga44-ag-bag

dalga44-ag-bag:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-ag-bag

_dalga44-ag-bag: $(X86_KAHIN_ON)
	@bash tests/drivers/ag/dalga44_bag.sh

.PHONY: dalga44-guc _dalga44-guc
test-drivers: dalga44-guc

dalga44-guc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-guc

_dalga44-guc: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_guc.sh

.PHONY: dalga44-yeniden _dalga44-yeniden
test-drivers: dalga44-yeniden

dalga44-yeniden:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-yeniden

_dalga44-yeniden: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_yeniden.sh

.PHONY: dalga44-uyku _dalga44-uyku
test-drivers: dalga44-uyku

dalga44-uyku:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-uyku

_dalga44-uyku: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_uyku.sh

.PHONY: dalga44-zaman _dalga44-zaman
test-drivers: dalga44-zaman

dalga44-zaman:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-zaman

_dalga44-zaman: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_zaman.sh

.PHONY: dalga44-donanim _dalga44-donanim
test-drivers: dalga44-donanim

dalga44-donanim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-donanim

_dalga44-donanim: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh

.PHONY: dalga44-pci _dalga44-pci
test-drivers: dalga44-pci

dalga44-pci:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-pci

_dalga44-pci: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh pci

.PHONY: dalga44-usb _dalga44-usb
test-drivers: dalga44-usb

dalga44-usb:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-usb

_dalga44-usb: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh usb

.PHONY: dalga44-cift-disk _dalga44-cift-disk
test-drivers: dalga44-cift-disk

dalga44-cift-disk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-cift-disk

_dalga44-cift-disk: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh cift

.PHONY: dalga44-envanter
test-drivers: dalga44-envanter

dalga44-envanter:
	@python3 -B tools/kapi/surucu_envanteri.py 44

.PHONY: dalga44-psci _dalga44-psci
test-drivers: dalga44-psci

dalga44-psci:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-psci

_dalga44-psci: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@bash tests/drivers/uart/dalga44_psci.sh

.PHONY: dalga44-kilavuz
test-drivers: dalga44-kilavuz

dalga44-kilavuz: calistir_dalga28_kilavuz

DALGA44_TAKIM_ILK ?= build/dalga44/son1
DALGA44_TAKIM_IKINCI ?= build/dalga44/son2

.PHONY: dalga44-takim-kaydi
dalga44-takim-kaydi:
	@python3 -B tools/codex/dalga44_takim_kaydi.py "$(DALGA44_TAKIM_ILK)" "$(DALGA44_TAKIM_IKINCI)"

.PHONY: dalga44-kayit _dalga44-kayit
test-drivers: dalga44-kayit

dalga44-kayit:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-kayit

_dalga44-kayit: $(X86_KAHIN_ON)
	@bash tests/drivers/ses/dalga44_hda.sh kayit

.PHONY: dalga44-ekran _dalga44-ekran
test-drivers: dalga44-ekran

dalga44-ekran:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-ekran

_dalga44-ekran: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh ekran

.PHONY: dalga44-rtl8139 _dalga44-rtl8139
test-drivers: dalga44-rtl8139

dalga44-rtl8139:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-rtl8139

_dalga44-rtl8139: $(X86_KAHIN_ON)
	@bash tests/drivers/ag/dalga44_intel.sh rtl8139

.PHONY: dalga44-pil _dalga44-pil
test-drivers: dalga44-pil

dalga44-pil:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga44-pil

_dalga44-pil: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga44_donanim.sh pil
