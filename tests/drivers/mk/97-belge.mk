# Bağımsız çağrı: make -f Makefile -f tests/drivers/mk/97-belge.mk belge97 yedi97
ifndef DALGA97_DAHIL
DALGA97_DAHIL := 1
.PHONY: belge97 yedi97
belge97:
	@python3 -B -X utf8 tools/belge/iddialar.py

# Konuk derleyicisinin önbelleksiz derlemesi tek başına üç dakikayı geçiyor.
dalga57-derle: yedi97
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
yedi97:
	+$(MAKE) -f Makefile -f tests/drivers/mk/97-belge.mk $@
else
yedi97: export KEMGU_ELF_ONBELLEK := 1
yedi97: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/uart tools/kapi -- tests/qemu/yedi_gorev.py
endif
endif
