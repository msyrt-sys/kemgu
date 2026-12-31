ifndef YAZMA209_DAHIL
YAZMA209_DAHIL := 1
.PHONY: calistir_yazma209
calistir_dalga35_arm_parite: calistir_yazma209
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_yazma209: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(wildcard tests/yazma209/*.kem.in)
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex tests/hizos186 -- tests/yazma209/kapi.py
else
calistir_yazma209:
	+$(MAKE) -f Makefile -f tests/drivers/mk/209-yazma.mk $@
endif
endif
