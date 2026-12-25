ifndef DALGA99_DAHIL
DALGA99_DAHIL := 1

# Kök takım köprüyü çağırır. Ayrı bölüm, aynı sınamayı joker listesinde tekrarlamaz.
.PHONY: calistir_chatgpt_kopru_bolum_99
calistir_chatgpt_kopru: calistir_chatgpt_kopru_bolum_99
kapi_sinifi_diger: calistir_chatgpt_kopru_bolum_99
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_chatgpt_kopru_bolum_99: d84_birim_hazir
else
calistir_chatgpt_kopru_bolum_99: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
endif
calistir_chatgpt_kopru_bolum_99:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/dalga99/bicim_test.kem
	@python3 -B -X utf8 tests/drivers/dalga99/sabotaj.py

endif
