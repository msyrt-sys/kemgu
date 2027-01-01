ifndef LIG215_DAHIL
LIG215_DAHIL := 1
.PHONY: calistir_lig215
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_lig215
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Her grup kendi geçici dizininde çalışır. Alt işçi sayısını make belirler.
LIG215_GRUP := metin json dizi sayi dosya regex
LIG215_ESLIK := $(addprefix konak267-215-,$(LIG215_GRUP))
.PHONY: konak267-olcum215 $(LIG215_ESLIK)
calistir_lig215: konak267-olcum215 $(LIG215_ESLIK)
	@echo "LIG215 OK"
konak267-olcum215 $(LIG215_ESLIK): $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
konak267-olcum215:
	@python3 -B -X utf8 tests/lig215/denetle.py --olcum $(LIG215_GRUP)
$(LIG215_ESLIK): konak267-215-%:
	@python3 -B -X utf8 tests/lig215/esle.py --adet 2048 --boz $*
else
calistir_lig215:
	+$(MAKE) -f Makefile -f tests/drivers/mk/215-lig.mk $@
endif
endif
