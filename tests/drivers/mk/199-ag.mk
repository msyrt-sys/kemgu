ifndef AG199_DAHIL
AG199_DAHIL := 1
.PHONY: calistir_ag199
calistir_dalga35_arm_parite: calistir_ag199
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
ifndef AG196_DAHIL
include tests/drivers/mk/196-ag.mk
endif
calistir_ag199: calistir_ag196 $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
    tests/qemu/say115.c $(wildcard tests/ag199/*.kem.in) tests/ag196/dma.kem.in
	@$(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) tests/hizos186 tests/ag196 -- tests/ag199/kapi.py
else
calistir_ag199:
	+$(MAKE) -f Makefile -f tests/drivers/mk/199-ag.mk $@
endif
endif
