ifndef G6_157_DAHIL
G6_157_DAHIL := 1
.PHONY: calistir_g6_157 calistir_g6_157_uzun g6_imaj157
# Kök takım bu önkoşulları sürücü alt yapımı üzerinden çağırır.
calistir_mmio_mock_test kapi_sinifi_diger: calistir_g6_157
dalga41-uzun: calistir_g6_157_uzun

calistir_g6_157:
	@python3 -B -X utf8 -Werror tests/g6_157/test_kosu.py

ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_g6_157_uzun g6_imaj157:
	+$(MAKE) -f Makefile -f tests/drivers/mk/157-g6.mk $@
else
D157_PY := $(D102_KONAK) konak $(D102_YOLLAR) tools/g6 --
D157_DAKIKA ?= 5
calistir_g6_157_uzun g6_imaj157: export KEMGU_ELF_ONBELLEK := 1
calistir_g6_157_uzun g6_imaj157: $(D107_ON)
calistir_g6_157_uzun:
	@$(D157_PY) tests/g6_157/prova.py
g6_imaj157:
	@$(D157_PY) tools/g6/imaj157.py "$(D157_IMAJ)" --sunucu "$(D157_SUNUCU)" --dakika "$(D157_DAKIKA)"
endif
endif
