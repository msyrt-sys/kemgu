ifndef BEKLE257_DAHIL
BEKLE257_DAHIL := 1

# Kök takımın x86 seri şemsiyesi sürücü tariflerini ayrıca okur.
.PHONY: calistir_bekle257
calistir_seri_qmp: calistir_bekle257
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_bekle257:
	+$(MAKE) -f Makefile -f tests/drivers/mk/257-bekle.mk $@
else
calistir_bekle257: $(wildcard tests/bekle257/test_*.py) tests/bekle257/say.py tests/qemu/bekle.py tests/qemu/seri257.py | $(BUILD)
	@timeout 300 $(D105_PY) tests/bekle257/kapi.py
endif
endif
