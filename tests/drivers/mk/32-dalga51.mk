
.PHONY: dalga51-yuva _dalga51-yuva
test-drivers: dalga51-yuva
dalga51-yuva:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-yuva: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh

.PHONY: dalga51-paket _dalga51-paket
test-drivers: dalga51-paket
dalga51-paket:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-paket: $(KEMGU) build/codegen$(EXE) $(RT)
	@mkdir -p build/dalga51; w=$$(mktemp -d build/dalga51/paket.XXXXXX); \
	  printf 'Dalga 51 paket ölçüm dizini %s\n' "$$w"; \
	  python3 -B tests/drivers/disk/dalga51_paket.py "$$w" && \
	  bash otomasyon/chatgpt/dogrula.sh "$$w/paket.kem" tests/drivers/disk/guncelleme_test.kem

.PHONY: dalga51-guncel _dalga51-guncel dalga51-grafik _dalga51-grafik
test-drivers: dalga51-guncel dalga51-grafik
dalga51-guncel dalga51-grafik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-guncel: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh guncel

_dalga51-grafik: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh grafik

.PHONY: dalga51-bos _dalga51-bos
dalga51-bos:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-bos: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh bos

.PHONY: dalga51-tik _dalga51-tik
test-drivers: dalga51-tik
dalga51-tik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-tik: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh tik

.PHONY: dalga51-acpi _dalga51-acpi
test-drivers: dalga51-acpi
dalga51-acpi:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-acpi: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh acpi

.PHONY: dalga51-cpu _dalga51-cpu
test-drivers: dalga51-cpu
dalga51-cpu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-cpu: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh cpu

.PHONY: dalga51-cubuk _dalga51-cubuk
test-drivers: dalga51-cubuk
dalga51-cubuk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-cubuk: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh cubuk

.PHONY: dalga51-guc-ayari _dalga51-guc-ayari
test-drivers: dalga51-guc-ayari
dalga51-guc-ayari:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-guc-ayari: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh guc-ayari

.PHONY: dalga51-kare _dalga51-kare
test-drivers: dalga51-kare
dalga51-kare:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-kare: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh kare

.PHONY: dalga51-arm _dalga51-arm
test-drivers: dalga51-arm
dalga51-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga51-arm

_dalga51-arm: calistir_kem_os_arm $(BUILD)/codegen
	@KEMGU_ARM_HIZ=tcg python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/disk tests/drivers/fs tools -- tests/qemu/dalga51_arm.py build/dalga51

.PHONY: dalga51-sure _dalga51-sure
dalga51-sure:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga51-sure: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga51_yuva.sh sure

test-drivers: dalga52-token dalga52-denetle dalga52-yedek dalga52-zamanli-yedek dalga52-baslangic
