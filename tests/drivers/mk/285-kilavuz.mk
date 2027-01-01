ifndef KILAVUZ285_DAHIL
KILAVUZ285_DAHIL := 1
.PHONY: kilavuz285 calistir_kilavuz285
calistir_dalga35_arm_parite: calistir_kilavuz285
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
kilavuz285 calistir_kilavuz285: private export KEMGU_HIZLANDIRICI := tcg
kilavuz285 calistir_kilavuz285: private export KEMGU_ELF_ONBELLEK := 1
kilavuz285 calistir_kilavuz285: calistir_kem_os_arm $(BUILD)/codegen$(EXE) test/kullanici/masaustu.kem \
        belgeler/oturum/oku.htm tests/kilavuz285/oturum.py
kilavuz285:
	@python3 -B -u -X utf8 tests/kilavuz285/oturum.py
calistir_kilavuz285: $(wildcard tests/kilavuz285/*.py belgeler/oturum/ekran/*.png) \
        belgeler/KEMGU_OS_Kullanici_Kilavuzu.md tools/codex/dalga27_yardim.py tests/masa218/olc.py
	@timeout 300 python3 -B -u -X utf8 tests/kilavuz285/kapi.py
else
kilavuz285 calistir_kilavuz285:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
