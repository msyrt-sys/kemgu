ifndef UYG192_DAHIL
UYG192_DAHIL := 1
# Sürücü takımında ölçüm mevcut ARM eşlik kapısının bir adımıdır.
# Tek başına çağrı: make -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192
ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
.PHONY: uyg192_olc
calistir_dalga35_arm_parite: uyg192_olc
uyg192_olc:
	+$(MAKE) -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192
else
.PHONY: calistir_uyg192
calistir_uyg192: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/uyg192/kapi.py
endif
endif
