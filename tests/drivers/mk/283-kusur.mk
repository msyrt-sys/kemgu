ifndef KUSUR283_DAHIL
KUSUR283_DAHIL := 1
.PHONY: calistir_kusur283
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_kusur283
calistir_kusur283: private export KEMGU_ELF_ONBELLEK := 1
calistir_kusur283: private export KEMGU_HIZLANDIRICI := tcg
calistir_kusur283: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        $(wildcard tests/kusur283/*) tests/kabuk259/gunluk.py test/kullanici/masaustu.kem \
        $(BUILD)/kdl_runtime.o tests/dizin212/model.py tests/qemu/say115.c drivers/fs/fat32_ara.kem \
        test/kullanici/indir.kem runtime/kullanici/ortak/kem_http.kem \
        drivers/fs/fat32_sektor.kem drivers/fs/fat32_sektor_yaz.kem test/ornekler/kem_os_x86_kabuk.kem
	@set -eu; pc=$$(mktemp -d "$(BUILD)/pc283.XXXXXXXX"); trap 'rm -rf "$$pc"' EXIT; \
	  UEFI_CALISMA_DIZINI="$$pc" UEFI_YALNIZ_DERLE=1 UEFI_DERLEYICI=$(BUILD)/codegen$(EXE) \
	    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh; \
	  python3 -B -X utf8 tests/kusur283/boy.py --sinir; \
	  timeout 60 sh -ec 'python3 -B -X utf8 tests/kusur283/sektor.py; \
	    exec python3 -B -u -X utf8 tests/kusur283/kapi.py "$$1"' kusur283 "$$pc"
else
calistir_kusur283:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
