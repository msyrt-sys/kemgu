# Doğrudan çağrı: make -f Makefile -f tests/drivers/mk/95-kural.mk calistir_kural_sabotaj
ifndef DALGA95_DAHIL
DALGA95_DAHIL := 1
.PHONY: calistir_kural_korpus calistir_kural_sabotaj
# Dil tanımı kapısı da kısa korpusu okur. Tarama yalnız geniş takımda.
dalga57-derle: calistir_kural_korpus calistir_kural_sabotaj
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kural_korpus calistir_kural_sabotaj:
	+$(MAKE) -f Makefile -f tests/drivers/mk/95-kural.mk $@
else
KURAL_IS ?= 4
calistir_kural_korpus: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/kural/korpus.py
calistir_kural_sabotaj: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/kural/test_fark.py
	@python3 -B -X utf8 tools/kural/olc.py --is $(KURAL_IS) --rapor $(BUILD)/kural_noktalar.tsv
endif
endif
