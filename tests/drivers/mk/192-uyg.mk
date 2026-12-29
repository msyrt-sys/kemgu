ifndef UYG192_DAHIL
UYG192_DAHIL := 1
.PHONY: calistir_uyg192
# ARM şemsiyesi çekirdeği bir kez sınar ve alt yapıma D84_ARM_HAZIR verir.
calistir_dalga35_arm_parite kapi_sinifi_arm-qemu: calistir_uyg192
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_uyg192: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/uyg192/kapi.py
else
calistir_uyg192:
	+$(MAKE) -f Makefile -f tests/drivers/mk/192-uyg.mk $@
endif
endif
