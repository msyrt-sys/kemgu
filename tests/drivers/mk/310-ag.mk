ifndef AG310_DAHIL
AG310_DAHIL := 1
.PHONY: calistir_ag310 calistir_nic310
calistir_dalga35_arm_parite: calistir_nic310
calistir_mmio_mock_test kapi_sinifi_diger: calistir_ag310
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ag310: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o $(wildcard tests/ag310/*) $(wildcard drivers/ag/*.kem) \
    test/ornekler/kem_os_x86_kabuk.kem test/ornekler/kem_os_vfs_ortak.kem test/ornekler/kem_os_x86_vfs_ortak.kem
	@timeout 600 python3 -IB -X utf8 tests/ag310/kapi.py
calistir_nic310: private export KEMGU_ELF_ONBELLEK := 1
calistir_nic310: $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) calistir_kem_os_arm
	@bash tests/ag310/nic.sh $(or $(NIC310),e1000 igb rtl8139 usb hub)
	@bash tests/ag310/nic.sh arm
else
calistir_ag310 calistir_nic310:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
