
.PHONY: dalga48-http-ps2 _dalga48-http-ps2
test-drivers: dalga48-http-ps2

dalga48-http-ps2:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-http-ps2

_dalga48-http-ps2: $(X86_KAHIN_ON)
	@PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/dalga48_http_ps2.py

.PHONY: dalga48-dayanik _dalga48-dayanik dalga48-dayanik-kisa _dalga48-dayanik-kisa
test-drivers: dalga48-dayanik-kisa

dalga48-dayanik dalga48-dayanik-kisa:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga48-dayanik: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga47_dayanik.sh --sure 7200 --en-az-tur 4 --kabuk-sabit

_dalga48-dayanik-kisa: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga47_dayanik.sh --sure 1 --durak 0 --en-az-tur 4 --kabuk-sabit

.PHONY: dalga48-erken _dalga48-erken
test-drivers: dalga48-erken

dalga48-erken:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga48-erken: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga48_acilis.sh

.PHONY: dalga48-bekci _dalga48-bekci
test-drivers: dalga48-bekci

dalga48-bekci:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga48-bekci: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga48_bekci.sh

.PHONY: dalga48-guvenli _dalga48-guvenli
test-drivers: dalga48-guvenli

dalga48-guvenli:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga48-guvenli: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga48_guvenli.sh

.PHONY: dalga48-duzenle _dalga48-duzenle
test-drivers: dalga48-duzenle

dalga48-duzenle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-duzenle

_dalga48-duzenle: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/duzenle_gecmis_test.kem
	@bash tests/drivers/ekran/dalga43_masaustu.sh duzenle-d48

.PHONY: dalga48-duzenle-buyuk _dalga48-duzenle-buyuk
test-drivers: dalga48-duzenle-buyuk

dalga48-duzenle-buyuk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-duzenle-buyuk

_dalga48-duzenle-buyuk: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/duzenle_indeks_test.kem
	@bash tests/drivers/ekran/dalga43_masaustu.sh duzenle-buyuk-d48

.PHONY: dalga48-duzenle-kapanis _dalga48-duzenle-kapanis
test-drivers: dalga48-duzenle-kapanis

dalga48-duzenle-kapanis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-duzenle-kapanis

_dalga48-duzenle-kapanis: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh duzenle-kapanis-d48

.PHONY: dalga48-duzenle-renk _dalga48-duzenle-renk
test-drivers: dalga48-duzenle-renk

dalga48-duzenle-renk:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-duzenle-renk

_dalga48-duzenle-renk: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh duzenle-renk-d48

.PHONY: dalga48-bildirim-paneli _dalga48-bildirim-paneli
test-drivers: dalga48-bildirim-paneli

dalga48-bildirim-paneli:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga48-bildirim-paneli

_dalga48-bildirim-paneli: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga43_masaustu.sh bildirim-paneli-d48

.PHONY: yuk-taramasi
yuk-taramasi:
	@python3 -B tests/qemu/dalga49_yuk_test.py
	@python3 -B tests/qemu/dalga48_yuk.py tara $(YUK_TARAMA_SECENEKLERI)
