ifndef AG227_DAHIL
AG227_DAHIL := 1
.PHONY: calistir_ag227
calistir_dalga35_arm_parite: calistir_ag227
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ag227: private export KEMGU_ELF_ONBELLEK := 1
calistir_ag227: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/ag227/*) tests/cekirdek207/olc207.py tests/cekirdek207/say207.c tests/ag196/boz.py \
        tests/drivers/ag/ssh_sifre_test.kem tests/drivers/ag/tls_kripto_test.kem tests/drivers/blok/aes_xts_test.kem \
        tests/drivers/kripto/dalga39_gcm_test.kem.in
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) -- tests/ag227/kapi.py
else
calistir_ag227:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
