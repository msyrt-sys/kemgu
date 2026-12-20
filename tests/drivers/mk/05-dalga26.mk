
.PHONY: calistir_dalga26_profil
calistir_dalga26_profil:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_profil_x86 _dalga26_profil_arm

.PHONY: _dalga26_profil_x86 _dalga26_profil_arm
_dalga26_profil_x86: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_profil.sh x86

_dalga26_profil_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@bash tests/drivers/dalga26_profil.sh arm

.PHONY: calistir_dalga26_pc _dalga26_pc
calistir_dalga26_pc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_pc

_dalga26_pc: $(X86_KAHIN_ON)
	@SUREC_KAHIN=pc_cpu_matris bash test/bm_x86_surec_harness.sh

.PHONY: calistir_dalga26_arm_ramfb _dalga26_arm_ramfb
calistir_dalga26_arm_ramfb:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_arm_ramfb

_dalga26_arm_ramfb: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/arm_ramfb_kahin.py

.PHONY: calistir_dalga26_arm_acilis _dalga26_arm_acilis
calistir_dalga26_arm_acilis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_arm_acilis

_dalga26_arm_acilis: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/arm_acilis_suresi.py

.PHONY: calistir_dalga26_arm_usb _dalga26_arm_usb
calistir_dalga26_arm_usb:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_arm_usb

_dalga26_arm_usb: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/arm_usb_kahin.py

DALGA26_ARM_OMUR ?= surec
.PHONY: calistir_dalga26_arm_omur _dalga26_arm_omur
calistir_dalga26_arm_omur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_arm_omur

_dalga26_arm_omur: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/arm_omur_kahin.py --is-yuku "$(DALGA26_ARM_OMUR)"

DALGA26_UYGULAMA ?= dosyalar
.PHONY: calistir_dalga26_uygulama _dalga26_uygulama
calistir_dalga26_uygulama:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_uygulama

_dalga26_uygulama: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_uygulama.sh "$(DALGA26_UYGULAMA)"

DALGA26_KARISIK_SANIYE ?= 25
.PHONY: calistir_dalga26_karisik _dalga26_karisik
calistir_dalga26_karisik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga26_karisik

_dalga26_karisik: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_omur.sh --karisik-saniye "$(DALGA26_KARISIK_SANIYE)"

# DAHIL DEĞİL (origin/main'de zaten kırık — D9 scope dışı):
#   virtio_blk_init_test     -> segfault: virtqueue_bagla `&Virtqueue` param codegen bug'ı (C-track fix bekliyor)
#   virtio_blk_config_test   -> assertion exit 1 (D4/D5)
#   virtqueue_bind/feature/mock_transport_test -> eksik `kullan` import (link hatası, test dosyası düzeltmesi)

.PHONY: calistir_ext2_meta
drivers_test: calistir_ext2_meta
calistir_ext2_meta:
	+$(MAKE) -f Makefile build/kemgu$(EXE) build/codegen$(EXE) build/kdl_runtime.o build/kdl_runtime_mmio.o
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/fs/ext2_meta_kahin.py

.PHONY: calistir_ext2_buyuk
drivers_test: calistir_ext2_buyuk
calistir_ext2_buyuk:
	+$(MAKE) -f Makefile build/kemgu$(EXE) build/codegen$(EXE) build/kdl_runtime.o build/kdl_runtime_mmio.o
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/fs/ext2_buyuk_kahin.py

.PHONY: calistir_ext2_vfs _calistir_ext2_vfs
calistir_ext2_vfs:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_ext2_vfs
_calistir_ext2_vfs: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga27_x86.sh ext2
