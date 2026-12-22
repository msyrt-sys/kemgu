# İki make dosyası birlikte yüklendiğinde tarifleri yalnız bir kez tanımla.
ifndef DALGA75_DAHIL
DALGA75_DAHIL := 1
.PHONY: calistir_x86_dayanim_kisa
test_tumu: calistir_x86_dayanim_kisa
kapi_sinifi_x86-qemu: calistir_x86_dayanim_kisa
calistir_x86_dayanim_kisa: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga75.py
endif
