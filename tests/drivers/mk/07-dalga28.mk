
.PHONY: calistir_dalga28_ext2 _calistir_dalga28_ext2
calistir_dalga28_ext2:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_ext2
_calistir_dalga28_ext2: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_ext2.sh

.PHONY: calistir_dalga28_ext2_dizin _calistir_dalga28_ext2_dizin
calistir_dalga28_ext2_dizin:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_ext2_dizin
_calistir_dalga28_ext2_dizin: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_ext2.sh dizin

.PHONY: calistir_dalga28_ext2_dolu _calistir_dalga28_ext2_dolu
calistir_dalga28_ext2_dolu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_ext2_dolu
_calistir_dalga28_ext2_dolu: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_ext2.sh dolu

.PHONY: calistir_dalga28_betik _calistir_dalga28_betik
calistir_dalga28_betik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_betik
_calistir_dalga28_betik: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh betik

.PHONY: calistir_dalga28_ortam _calistir_dalga28_ortam
calistir_dalga28_ortam:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_ortam
_calistir_dalga28_ortam: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh ortam

.PHONY: calistir_dalga28_arsiv _calistir_dalga28_arsiv
calistir_dalga28_arsiv:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_arsiv
_calistir_dalga28_arsiv: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh arsiv

.PHONY: calistir_dalga28_gzip _calistir_dalga28_gzip
calistir_dalga28_gzip:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_gzip
_calistir_dalga28_gzip: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh gzip

.PHONY: calistir_dalga28_targz _calistir_dalga28_targz
calistir_dalga28_targz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_targz
_calistir_dalga28_targz: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh targz

.PHONY: calistir_dalga28_arm_ext2 _calistir_dalga28_arm_ext2
calistir_dalga28_arm_ext2:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_arm_ext2
_calistir_dalga28_arm_ext2: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/fs tools -- tests/qemu/dalga28_arm_ext2_kahin.py

.PHONY: calistir_dalga28_arm_acilis _calistir_dalga28_arm_acilis
calistir_dalga28_arm_acilis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_arm_acilis
_calistir_dalga28_arm_acilis: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga28_arm_acilis_kahin.py --azami-konuk-ms 40 --azami-tcg-ms 75

.PHONY: calistir_dalga28_daha _calistir_dalga28_daha
calistir_dalga28_daha:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_daha
_calistir_dalga28_daha: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh daha

.PHONY: calistir_dalga28_tablo _calistir_dalga28_tablo
calistir_dalga28_tablo:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_tablo
_calistir_dalga28_tablo: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh tablo

.PHONY: calistir_dalga28_kilavuz
calistir_dalga28_kilavuz:
	@python3 tools/codex/dalga27_kilavuz.py

.PHONY: calistir_dalga28_gzip_yaz _calistir_dalga28_gzip_yaz
calistir_dalga28_gzip_yaz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_gzip_yaz
_calistir_dalga28_gzip_yaz: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga28_kabuk.sh gzip_yaz

.PHONY: calistir_dalga28_ext2_fsck _calistir_dalga28_ext2_fsck
calistir_dalga28_ext2_fsck:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_ext2_fsck
_calistir_dalga28_ext2_fsck: $(X86_KAHIN_ON)
	@PYTHONPATH=tests/drivers/fs bash tests/drivers/dalga28_kabuk.sh ext2_fsck

.PHONY: calistir_dalga28_arm_izleme _calistir_dalga28_arm_izleme
calistir_dalga28_arm_izleme:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga28_arm_izleme
_calistir_dalga28_arm_izleme: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga28_arm_izleme_kahin.py

.PHONY: calistir_dalga28_qmp_akisi
calistir_dalga28_qmp_akisi:
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/qmp_akisi_test.py
