# Bağımsız çağrı: make -f Makefile -f tests/drivers/mk/91-donusum.mk calistir_donusum
ifndef DALGA91_DAHIL
DALGA91_DAHIL := 1
.PHONY: calistir_donusum
# Tam takımda (110-mk-takim.mk): geniş takımdayken kapanan kayıt fark edilmemişti (D-1120).
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_donusum:
	+$(MAKE) -f Makefile -f tests/drivers/mk/91-donusum.mk calistir_donusum
else
calistir_donusum: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/derleyici/donusum/sina.py
	@python3 -B -X utf8 tools/donusum/kapi.py
endif
endif
