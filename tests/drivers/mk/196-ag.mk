ifndef AG196_DAHIL
AG196_DAHIL := 1
.PHONY: calistir_ag196
# ARM alt yapımı hazır imajı kullanır. Tek başına da aynı bağımlılıklar geçerli.
calistir_dalga35_arm_parite: calistir_ag196
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ag196: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
    tests/qemu/say115.c tests/drivers/ag/tcp_akis196_test.kem $(wildcard tests/ag196/*.kem.in)
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 -- tests/ag196/kapi.py
else
calistir_ag196:
	+$(MAKE) -f Makefile -f tests/drivers/mk/196-ag.mk $@
endif
endif
