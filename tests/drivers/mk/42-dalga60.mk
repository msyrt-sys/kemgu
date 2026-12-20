
.PHONY: test-dalga60 dalga60-kutu
test-drivers: test-dalga60
test-dalga60: dalga60-kutu
dalga60-kutu:
	@bash otomasyon/chatgpt/dogrula.sh $(addprefix tests/drivers/uygulama/t2_,$(addsuffix _test.kem,agac kutu))

.PHONY: dalga60-yerlesim
test-dalga60: dalga60-yerlesim
dalga60-yerlesim:
	@bash otomasyon/chatgpt/dogrula.sh $(addprefix tests/drivers/uygulama/t2_,$(addsuffix _test.kem,blok satir sinir kaydir boya tablo alt))

.PHONY: dalga60-ekran _dalga60-ekran
test-dalga60: dalga60-ekran
dalga60-ekran:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga60-ekran: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga60_ekran.py build/$$d || exit $$?; done

.PHONY: dalga60-ag
test-dalga60: dalga60-ag
dalga60-ag:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t2_url_test.kem
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t2_icerik_test.kem

.PHONY: dalga60-getir _dalga60-getir
test-dalga60: dalga60-getir
dalga60-getir:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga60-getir: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga60_ag.py build/$$d || exit $$?; done

.PHONY: dalga60-masa _dalga60-masa
test-dalga60: dalga60-masa
dalga60-masa:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga60-masa: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t2_okuma_test.kem
	@for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga60_ag.py build/$$d masa || exit $$?; done

.PHONY: dalga60-envanter
test-dalga60: dalga60-envanter
dalga60-envanter:
	@python3 -B tools/kapi/guvensiz.py --derleyici build/codegen
	@python3 -B tests/drivers/tarayici/envanter.py
	@python3 -B tests/drivers/tarayici/belge.py

.PHONY: dalga60-olcum
dalga60-olcum:
	@python3 -B tests/drivers/tarayici/olcum_t2.py
