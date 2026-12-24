ifndef KILAVUZ_DAHIL
KILAVUZ_DAHIL := 1

.PHONY: kurulum_komutlari
calistir_kurulum: kurulum_komutlari
kurulum_komutlari:
	@python3 -B -X utf8 tools/kapi/kurulum.py

.PHONY: calistir_kilavuz
test_tumu: calistir_kilavuz
kapi_sinifi_x86-qemu: calistir_kilavuz
calistir_kilavuz: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py x86_64 tests/qemu tests/drivers/uart tools/kapi -- tests/qemu/kilavuz_oturum.py

.PHONY: calistir_belge_baglari
test_tumu: calistir_belge_baglari
kapi_sinifi_diger: calistir_belge_baglari
calistir_belge_baglari:
	@python3 -B -X utf8 tools/kapi/belge_baglari.py
endif
