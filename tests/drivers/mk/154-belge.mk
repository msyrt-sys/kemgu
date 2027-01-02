# Doğrudan: make -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154
ifndef BELGE154_DAHIL
BELGE154_DAHIL := 1
.PHONY: calistir_belge154

# Dalga 137 ile aynı alt make. Ana takımda bağ kapısı ayrıca kayıtlıdır.
calistir_seri_qmp: calistir_belge154
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_belge154:
	+$(MAKE) -f Makefile -f tests/drivers/mk/154-belge.mk $@
else
ifneq ($(filter calistir_belge154,$(MAKECMDGOALS)),)
calistir_belge154: calistir_belge_baglari
endif
calistir_belge154: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/belge/denetle154.py
	@python3 -B -X utf8 tests/belge154/sabotaj.py
endif
endif
