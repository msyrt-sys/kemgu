# Bağımsız çağrı: make -f Makefile -f tests/drivers/mk/91-donusum.mk calistir_donusum
ifndef DALGA91_DAHIL
DALGA91_DAHIL := 1
.PHONY: calistir_donusum
# Kök Makefile sürücü parçalarını yalnız alt make içinde topluca yüklüyor.
# Geniş takımdaki derleme sınaması aynı konak derleyicisini kullanır.
dalga57-derle: calistir_donusum
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_donusum:
	+$(MAKE) -f Makefile -f tests/drivers/mk/91-donusum.mk calistir_donusum
else
calistir_donusum: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/derleyici/donusum/sina.py
	@python3 -B -X utf8 tools/donusum/kapi.py
endif
endif
