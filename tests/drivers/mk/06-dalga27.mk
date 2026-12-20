
DALGA27_KABUK ?= ikame
.PHONY: calistir_dalga27_kabuk _calistir_dalga27_kabuk
calistir_dalga27_kabuk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_kabuk
_calistir_dalga27_kabuk: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh "$(DALGA27_KABUK)"

.PHONY: calistir_dalga27_tcp32 _calistir_dalga27_tcp32
calistir_dalga27_tcp32:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_tcp32
_calistir_dalga27_tcp32: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh tcp32

.PHONY: calistir_dalga27_sohbet _calistir_dalga27_sohbet
calistir_dalga27_sohbet:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_sohbet
_calistir_dalga27_sohbet: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh sohbet

.PHONY: calistir_dalga27_istatistik _calistir_dalga27_istatistik
calistir_dalga27_istatistik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_istatistik
_calistir_dalga27_istatistik: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh istatistik

.PHONY: calistir_dalga27_arm_fat32 _calistir_dalga27_arm_fat32
calistir_dalga27_arm_fat32:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_arm_fat32
_calistir_dalga27_arm_fat32: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/arm_fat_kahin.py --iki-derleyici

.PHONY: calistir_dalga27_arm_nvme _calistir_dalga27_arm_nvme
calistir_dalga27_arm_nvme:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_arm_nvme
_calistir_dalga27_arm_nvme: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/arm_nvme_kahin.py

.PHONY: calistir_dalga27_acilis _calistir_dalga27_acilis
calistir_dalga27_acilis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_acilis
_calistir_dalga27_acilis: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_acilis.sh

.PHONY: calistir_dalga27_acilis_ekran _calistir_dalga27_acilis_ekran
calistir_dalga27_acilis_ekran:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_acilis_ekran
_calistir_dalga27_acilis_ekran: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh acilis-ekran

.PHONY: calistir_dalga27_arm_ag _calistir_dalga27_arm_ag
calistir_dalga27_arm_ag:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga27_arm_ag
_calistir_dalga27_arm_ag: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga27_arm_ag_kahin.py
