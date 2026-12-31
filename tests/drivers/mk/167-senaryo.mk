ifndef DALGA167_DAHIL
DALGA167_DAHIL := 1
.PHONY: calistir_senaryo167
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Çizim birim sınaması temiz ağaçta da konak çalışma nesnesini kullanır.
_calistir_dalga29_ciz: $(BUILD)/kdl_runtime.o
# Yalnız TCG'de ölçülen eşik. KVM ve doğrudan ölçümler kendi sınırını korur.
_calistir_dalga28_arm_acilis: private export KEMGU_D28_TCG_MS := 75
# guc_s3_kur yalnız TCG kimliğinde FACS vektörünü kurar. Açık ve
# kapalı deneylerin tek farkı ICH9-LPC.disable_s3 olmalı.
_dalga44-uyku _dalga51-guc-ayari: export KEMGU_HIZLANDIRICI := tcg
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
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: fcntl ve resource yok): $@",@python3 -IB -X utf8 tests/drivers/senaryo167/denetle.py)
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: fcntl ve resource yok): $@",@python3 -IB -X utf8 tests/drivers/senaryo167/sina.py)
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: fcntl ve resource yok): $@",@python3 -IB -X utf8 tests/drivers/senaryo167/bozma.py)
endif
