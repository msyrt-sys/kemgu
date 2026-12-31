ifndef HTML273_DAHIL
HTML273_DAHIL := 1
.PHONY: calistir_html273
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_html273
calistir_html273: private export KEMGU_HIZLANDIRICI := tcg
calistir_html273: private export KEMGU_ELF_ONBELLEK := 1
calistir_html273: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        $(wildcard tests/html273/*.py belgeler/kitaplik/*.html test/kullanici/tarayici/*.kem) \
        test/kullanici/masaustu.kem tests/html264/duzen.py tests/masa261/masa.py \
        tests/masa254/gunluk.py tests/masa248/olc248.py tests/masa248/bellek.kem.in \
        tests/masa218/olc.py tests/cekirdek207/say207.c tests/qemu/cizim135.kem.in
	@set -eu; pc=$$(mktemp -d "$(BUILD)/pc273.XXXXXXXX"); trap 'rm -rf "$$pc"' EXIT; \
	  UEFI_CALISMA_DIZINI="$$pc" UEFI_YALNIZ_DERLE=1 UEFI_DERLEYICI=$(BUILD)/codegen$(EXE) \
	    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh; \
	  timeout 150 python3 -B -u -X utf8 tests/html273/kapi.py --pc "$$pc"
else
calistir_html273:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
