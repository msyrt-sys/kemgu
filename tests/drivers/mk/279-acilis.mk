ifndef ACILIS279_DAHIL
ACILIS279_DAHIL := 1
.PHONY: calistir_acilis279
calistir_dalga35_arm_parite: calistir_acilis279
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_acilis279: private export KEMGU_ELF_ONBELLEK := 1
calistir_acilis279: $(X86_KAHIN_ON) calistir_kem_os_arm $(BUILD)/kdl_runtime.o \
        $(BUILD)/kdl_runtime_mmio.o $(wildcard tests/acilis279/*) \
        tests/acilis223/olc.py tests/acilis223/say.c tests/acilis223/boyut.py \
        runtime/mimari/arm64/kem_fd_hw.kem runtime/mimari/arm64/kem_surec_hw.kem \
        runtime/mimari/arm64/kem_vfs_hw.kem runtime/mimari/x86_64/kem_ekran_bga.kem \
        runtime/kem_ag_arm.kem $(wildcard tests/x86ilkel253/*)
	@timeout 300 python3 -B -X utf8 tests/acilis279/kapi.py
else
calistir_acilis279:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
