# Doğrudan çağrı: make -f Makefile -f tests/drivers/mk/94-programlar.mk calistir_programlar
# Kök takım aynı kısa sınamayı kitap bölümünden yürütür.
ifndef DALGA94_DAHIL
DALGA94_DAHIL := 1
.PHONY: calistir_programlar programlar94-genis programlar94-uzun programlar94-basarim
# 91-donusum.mk gibi, geniş takımın konak derleme kapısından da erişilir.
dalga57-derle: calistir_programlar
dalga48-dayanik: programlar94-uzun
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_programlar programlar94-genis programlar94-uzun programlar94-basarim:
	+$(MAKE) -f Makefile -f tests/drivers/mk/94-programlar.mk $@
else
calistir_programlar programlar94-genis programlar94-uzun programlar94-basarim: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
calistir_programlar:
	@python3 -B -X utf8 tests/programlar/kapi.py
programlar94-genis:
	@python3 -B -X utf8 tests/programlar/kapi.py --genis
programlar94-uzun:
	@python3 -B -X utf8 tests/programlar/kapi.py --uzun
programlar94-basarim:
	@python3 -B -X utf8 tests/programlar/basarim.py
endif
endif
