ifndef KILAVUZ137_DAHIL
KILAVUZ137_DAHIL := 1

# Dalga 98 gibi kökün çağırdığı sürücü alt yapımından erişilir.
# Doğrudan çağrı: make -f Makefile -f tests/drivers/mk/137-kilavuz.mk calistir_kilavuz137
calistir_seri_qmp: calistir_kilavuz137
.PHONY: calistir_kilavuz137 kilavuz137_belge
lint: kilavuz137_belge
kilavuz137_belge:
	@python3 -B -X utf8 tests/drivers/kilavuz137/belge.py

ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kilavuz137:
	+$(MAKE) -f Makefile -f tests/drivers/mk/137-kilavuz.mk $@
else
calistir_kilavuz137: export KEMGU_ELF_ONBELLEK := 1
calistir_kilavuz137: kilavuz137_belge $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tests/drivers/uart tools tools/codex tools/kapi -- tests/drivers/kilavuz137/oturum.py
endif
endif
