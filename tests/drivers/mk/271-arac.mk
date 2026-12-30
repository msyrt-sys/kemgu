ifndef ARAC271_DAHIL
ARAC271_DAHIL := 1
.PHONY: calistir_arac271
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_dalga35_arm_parite: calistir_arac271
# Çekirdekler önkoşul. Kullanıcı ELF'leri ve iki konuk aynı dakikayı paylaşır.
calistir_arac271: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/codegen$(EXE) \
        $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o tests/ag196/boz.py \
        $(wildcard tests/arac271/*) tests/kabuk259/gunluk.py tests/qemu/say115.c \
        test/ornekler/kem_os_x86_kabuk.kem drivers/ag/http.kem \
        $(addprefix test/kullanici/,indir.kem cozumle.kem sunucu.kem ssh.kem)
	@set -eu; pc=$$(mktemp -d "$(BUILD)/pc271.XXXXXXXX"); trap 'rm -rf "$$pc"' EXIT; \
	  UEFI_CALISMA_DIZINI="$$pc" UEFI_YALNIZ_DERLE=1 UEFI_DERLEYICI=$(BUILD)/codegen$(EXE) \
	    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh; \
	  timeout 60 sh -ec 'python3 -B -X utf8 tests/arac271/sinir.py; \
	    exec python3 -B -u -X utf8 tests/arac271/kos.py --pc "$$1" --olc' arac271 "$$pc"
else
calistir_arac271:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
