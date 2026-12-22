# İki make dosyası birlikte yüklendiğinde tarifleri yalnız bir kez tanımla.
ifndef DALGA75_DAHIL
DALGA75_DAHIL := 1
.PHONY: calistir_x86_dayanim_kisa calistir_x86_dayanim_uzun
test_tumu: calistir_x86_dayanim_kisa
kapi_sinifi_x86-qemu: calistir_x86_dayanim_kisa
calistir_x86_dayanim_kisa calistir_x86_dayanim_uzun: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga75.py $(if $(filter calistir_x86_dayanim_uzun,$@),--sure $(SURE))

.PHONY: calistir_g6_gunluk
test_tumu: calistir_g6_gunluk
kapi_sinifi_diger: calistir_g6_gunluk
calistir_g6_gunluk: | $(BUILD)
	@python3 -B -X utf8 tests/drivers/uart/dayanim_test.py
	@python3 -B -X utf8 tests/drivers/uart/kapi75_test.py
endif
