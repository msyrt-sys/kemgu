ifndef KILAVUZ285_DAHIL
KILAVUZ285_DAHIL := 1
.PHONY: kilavuz285
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
kilavuz285: private export KEMGU_HIZLANDIRICI := tcg
kilavuz285: private export KEMGU_ELF_ONBELLEK := 1
kilavuz285: calistir_kem_os_arm $(BUILD)/codegen$(EXE) test/kullanici/masaustu.kem \
        belgeler/oturum/oku.htm tests/kilavuz285/oturum.py
	@python3 -B -u -X utf8 tests/kilavuz285/oturum.py
else
kilavuz285:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
