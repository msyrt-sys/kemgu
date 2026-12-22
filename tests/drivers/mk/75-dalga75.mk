# İki make dosyası birlikte yüklendiğinde tarifleri yalnız bir kez tanımla.
ifndef DALGA75_DAHIL
DALGA75_DAHIL := 1
.PHONY: calistir_x86_dayanim_kisa calistir_x86_dayanim_uzun
test_tumu: calistir_x86_dayanim_kisa
kapi_sinifi_x86-qemu: calistir_x86_dayanim_kisa
calistir_x86_dayanim_kisa calistir_x86_dayanim_uzun: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga75.py $(if $(filter calistir_x86_dayanim_uzun,$@),--sure $(SURE))
endif
