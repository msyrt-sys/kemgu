ifndef OSHIZ220_DAHIL
OSHIZ220_DAHIL := 1
.PHONY: calistir_oshiz220
calistir_dalga35_arm_parite: calistir_oshiz220
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Konakta kosar, QEMU istemez. Iki derleyici ve bozmalar.
calistir_oshiz220: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(wildcard tests/oshiz220/*)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/oshiz220/kapi.py
else
calistir_oshiz220:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
