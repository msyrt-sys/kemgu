ifndef SERI262_DAHIL
SERI262_DAHIL := 1
.PHONY: calistir_seri262
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_seri262
# İki üretim çekirdeğini hazırladıktan sonra tüm seri deneyler tek süreyi paylaşır.
calistir_seri262: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        tests/seri262/seri.py tests/seri262/terminal.py tests/seri262/ortak.py tests/seri262/ortak_test.kem.in \
        test/ornekler/kem_os_x86_kabuk.kem test/kullanici/echo.kem test/kullanici/grep.kem \
        drivers/seri/kabuk.kem drivers/seri/ekran.kem drivers/seri/tamamla.kem
	@set -eu; pc=$$(mktemp -d "$(BUILD)/pc262.XXXXXXXX"); trap 'rm -rf "$$pc"' EXIT; \
	  UEFI_CALISMA_DIZINI="$$pc" UEFI_YALNIZ_DERLE=1 UEFI_DERLEYICI=$(BUILD)/codegen$(EXE) \
	    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh; \
	  timeout 60 bash -ec 'python3 -B -X utf8 tests/seri262/ortak.py >"$$1/ortak.kem"; \
	    bash otomasyon/chatgpt/dogrula.sh "$$1/ortak.kem"; \
	    python3 -B -u -X utf8 tests/seri262/seri.py --pc "$$1"' seri262 "$$pc"
else
calistir_seri262:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
