
.PHONY: dalga49-giris _dalga49-giris
test-drivers: dalga49-giris
dalga49-giris:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-giris

_dalga49-giris: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh yerel-giris-d49

.PHONY: dalga49-arm-fs _dalga49-arm-fs
test-drivers: dalga49-arm-fs
dalga49-arm-fs:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-arm-fs

_dalga49-arm-fs: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@mkdir -p build/dalga49
	@w=$$(mktemp -d build/dalga49/arm-fs.XXXXXX); 		PYTHONDONTWRITEBYTECODE=1 		python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/fs tests/drivers/disk tests/drivers/ag tools -- tests/drivers/fs/dalga49_arm_fs.py "$$w"

.PHONY: dalga49-cop-yas _dalga49-cop-yas
test-drivers: dalga49-cop-yas
dalga49-cop-yas:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-cop-yas

_dalga49-cop-yas: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh cop-yas-d49

.PHONY: dalga49-zip-yaz _dalga49-zip-yaz
test-drivers: dalga49-zip-yaz
dalga49-zip-yaz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga49-zip-yaz

_dalga49-zip-yaz: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh zip-yaz-d49
