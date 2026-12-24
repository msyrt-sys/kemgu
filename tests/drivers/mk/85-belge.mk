ifndef KILAVUZ_DAHIL
KILAVUZ_DAHIL := 1

.PHONY: kurulum_komutlari
calistir_kurulum: kurulum_komutlari
kurulum_komutlari:
	@python3 -B -X utf8 tools/kapi/kurulum.py

# Metin üreticisinin dinamik okuduğu kaynakları seçiciye de bildir.
calistir_bm_x86_belge15: $(wildcard test/kullanici/kilavuz/*.kem)

.PHONY: calistir_kilavuz
test_tumu: calistir_kilavuz
kapi_sinifi_x86-qemu: calistir_kilavuz
calistir_kilavuz: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/uart tools/kapi -- tests/qemu/kilavuz_oturum.py

.PHONY: calistir_belge_baglari
test_tumu: calistir_belge_baglari
kapi_sinifi_diger: calistir_belge_baglari
calistir_belge_baglari:
	@python3 -B -X utf8 tools/kapi/belge_baglari.py

.PHONY: calistir_gop_tam_hd
test_tumu: calistir_gop_tam_hd
kapi_sinifi_x86-qemu: calistir_gop_tam_hd
calistir_gop_tam_hd: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/uart tools/codex tools/g6 -- tests/drivers/uart/ekran85.py
endif
