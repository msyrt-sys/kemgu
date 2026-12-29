ifndef DALGA167_DAHIL
DALGA167_DAHIL := 1
.PHONY: calistir_senaryo167
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Çizim birim sınaması temiz ağaçta da konak çalışma nesnesini kullanır.
_calistir_dalga29_ciz: $(BUILD)/kdl_runtime.o
test_tumu kapi_sinifi_diger: calistir_senaryo167
endif
# Yaş kaydıyla aynı veriyi kullan. Teslimde --zorunlu eşleşme ister.
calistir_sabotaj158: yerlesim167_uyari
.PHONY: yerlesim167_uyari yerlesim167_teslim
yerlesim167_uyari:
	@python3 -IB -X utf8 tools/kosucu/yerlesim167.py
yerlesim167_teslim:
	@python3 -IB -X utf8 tools/kosucu/yerlesim167.py --zorunlu
calistir_senaryo167: | build
	@python3 -IB -X utf8 tests/drivers/senaryo167/denetle.py
	@python3 -IB -X utf8 tests/drivers/senaryo167/sina.py
	@python3 -IB -X utf8 tests/drivers/senaryo167/bozma.py
endif
