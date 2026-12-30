ifndef KABUK259_DAHIL
KABUK259_DAHIL := 1
.PHONY: calistir_kabuk259
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_kabuk259
# Çekirdekler önkoşuldur. İki konuk aynı 60 saniyeyi paylaşır.
calistir_kabuk259: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        tests/kabuk259/gunluk.py test/ornekler/kem_os_x86_kabuk.kem \
        $(addprefix test/kullanici/,hesap.kem echo.kem kedi.kem wc.kem grep.kem head.kem tail.kem)
	@set -eu; pc=$$(mktemp -d "$(BUILD)/pc259.XXXXXXXX"); trap 'rm -rf "$$pc"' EXIT; \
	  UEFI_CALISMA_DIZINI="$$pc" UEFI_YALNIZ_DERLE=1 UEFI_DERLEYICI=$(BUILD)/codegen$(EXE) \
	    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh; \
	  timeout 60 python3 -B -u -X utf8 tests/kabuk259/gunluk.py --pc "$$pc"
else
calistir_kabuk259:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
