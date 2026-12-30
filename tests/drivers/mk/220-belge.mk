# Konak şemsiyesi sürücü tariflerini birlikte yükler.
ifndef BELGE220_DAHIL
BELGE220_DAHIL := 1
.PHONY: belge220 belge220_ilk
calistir_mmio_mock_test: belge220
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
belge220 belge220_ilk:
	+$(MAKE) -f Makefile -f tests/drivers/mk/220-belge.mk $@
else
belge220: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -IB -X utf8 tests/belge220/kitap.py
	@python3 -IB -X utf8 tests/belge220/tani.py
	@python3 -IB -X utf8 tests/belge220/kitaplik.py
	@python3 -IB -X utf8 tests/belge220/ilk.py --metin
	@python3 -IB -X utf8 tests/belge220/sade.py

# Temiz derleme ayrıdır. Takımın kurulum kapısı tohumu zaten kurar.
belge220_ilk: | $(BUILD)
	@python3 -IB -X utf8 tests/belge220/ilk.py
endif
endif
