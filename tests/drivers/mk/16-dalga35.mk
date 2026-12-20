
.PHONY: calistir_dalga35_omur _calistir_dalga35_omur
calistir_dalga35_omur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_omur

_calistir_dalga35_omur: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_omur.sh --kip dosya --adet 1000 --tur-butcesi 4096

.PHONY: calistir_dalga35_ag_boru _calistir_dalga35_tcp _calistir_dalga35_boru
calistir_dalga35_ag_boru:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_tcp _calistir_dalga35_boru

_calistir_dalga35_tcp: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_omur.sh --kip tcp --adet 60 --tur-butcesi 1024

_calistir_dalga35_boru: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga26_omur.sh --kip boru --adet 1000 --tur-butcesi 1024

.PHONY: calistir_dalga35_dns _calistir_dalga35_dns
calistir_dalga35_dns:
	+@if command -v nc >/dev/null && command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_dns; \
	else \
		echo 'ATLANDI (nc, QEMU veya OVMF yok): DNS TCP guestfwd'; \
	fi

_calistir_dalga35_dns: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh dns

.PHONY: calistir_dalga35_http _calistir_dalga35_http
calistir_dalga35_http:
	+@if command -v curl >/dev/null && command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_http; \
	else \
		echo 'ATLANDI (curl, QEMU veya OVMF yok): HTTP kalıcı bağlantı'; \
	fi

_calistir_dalga35_http: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh http

.PHONY: calistir_dalga35_bag _calistir_dalga35_bag
calistir_dalga35_bag:
	+@if command -v debugfs >/dev/null && command -v e2fsck >/dev/null && command -v mke2fs >/dev/null && command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_bag; \
	else \
		echo 'ATLANDI (e2fsprogs, QEMU veya OVMF yok): ext2 sembolik bağ'; \
	fi

_calistir_dalga35_bag: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh bag

.PHONY: calistir_dalga35_lfn _calistir_dalga35_lfn
calistir_dalga35_lfn:
	+@if command -v fsck.fat >/dev/null && command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_lfn; \
	else \
		echo 'ATLANDI (fsck.fat, QEMU veya OVMF yok): FAT32 uzun ad'; \
	fi

_calistir_dalga35_lfn: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/fs/fat32_lfn_test.kem
	@bash tests/drivers/dalga35_x86.sh lfn

.PHONY: calistir_dalga35_izle _calistir_dalga35_izle
calistir_dalga35_izle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_izle

_calistir_dalga35_izle: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh izle

.PHONY: calistir_dalga35_is _calistir_dalga35_is
calistir_dalga35_is:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_is

_calistir_dalga35_is: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh is

.PHONY: calistir_dalga35_tab _calistir_dalga35_tab
calistir_dalga35_tab:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_tab

_calistir_dalga35_tab: $(X86_KAHIN_ON)
	bash tests/drivers/dalga35_x86.sh tab

.PHONY: calistir_dalga35_bul _calistir_dalga35_bul
calistir_dalga35_bul:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_bul

_calistir_dalga35_bul: $(X86_KAHIN_ON)
	bash tests/drivers/dalga35_x86.sh bul

.PHONY: calistir_dalga35_gezgin _calistir_dalga35_gezgin
calistir_dalga35_gezgin:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_gezgin

_calistir_dalga35_gezgin: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh gezgin

.PHONY: calistir_dalga35_resim _calistir_dalga35_resim
calistir_dalga35_resim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_resim

_calistir_dalga35_resim: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh resim

.PHONY: calistir_dalga35_zip _calistir_dalga35_zip
calistir_dalga35_zip:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_zip

_calistir_dalga35_zip: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh zip

.PHONY: calistir_dalga35_duzenle _calistir_dalga35_duzenle
calistir_dalga35_duzenle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_duzenle

_calistir_dalga35_duzenle: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga35_x86.sh duzenle

.PHONY: calistir_dalga35_arm_omur _calistir_dalga35_arm_omur
calistir_dalga35_arm_omur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_arm_omur

_calistir_dalga35_arm_omur: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga35_arm_omur_kahin.py

.PHONY: calistir_dalga35_arm_parite _calistir_dalga35_arm_parite
calistir_dalga35_arm_parite:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga35_arm_parite

_calistir_dalga35_arm_parite: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tests/drivers/fs tools -- tests/qemu/dalga35_arm_parite_kahin.py

DALGA35_X86_KAPILARI := omur tcp boru dns http bag lfn izle is tab bul gezgin resim zip duzenle
.PHONY: test_dalga35 _test_dalga35 _test_dalga35_pencere
test_dalga35:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _test_dalga35

_test_dalga35: $(addprefix _calistir_dalga35_,$(DALGA35_X86_KAPILARI)) _test_dalga35_pencere \
	_calistir_dalga35_arm_omur _calistir_dalga35_arm_parite calistir_bm_x86_belge15 lint

_test_dalga35_pencere: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga33_x86.sh pencere
