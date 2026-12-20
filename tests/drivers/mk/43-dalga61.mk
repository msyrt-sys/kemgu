
.PHONY: test-dalga61
test-drivers: test-dalga61

.PHONY: dalga61-stil
test-dalga61: dalga61-stil
dalga61-stil:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_stil_test.kem

.PHONY: dalga61-dis
test-dalga61: dalga61-dis
dalga61-dis:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_dis_test.kem

.PHONY: dalga61-qemu _dalga61-qemu dalga61-ek _dalga61-ek
test-dalga61: dalga61-qemu dalga61-ek
dalga61-qemu dalga61-ek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga61-qemu: DALGA61_QEMU := stil gonder alan resim cerez gezin
_dalga61-ek: DALGA61_QEMU := yazi genis yer bozuk
_dalga61-qemu _dalga61-ek: $(X86_KAHIN_ON)
	@for kip in $(DALGA61_QEMU); do for d in kemgu codegen; do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga61.py build/$$d $$kip || exit $$?; done; done

.PHONY: dalga61-bulanik
test-dalga61: dalga61-bulanik
dalga61-bulanik:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_bulanik_test.kem

.PHONY: dalga61-form
test-dalga61: dalga61-form
dalga61-form:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_form_test.kem

.PHONY: dalga61-gonder
test-dalga61: dalga61-gonder
dalga61-gonder:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_gonder_test.kem

.PHONY: dalga61-alan
test-dalga61: dalga61-alan
dalga61-alan:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_alan_test.kem

.PHONY: dalga61-resim
test-dalga61: dalga61-resim
dalga61-resim:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_resim_test.kem

.PHONY: dalga61-resim-bulanik
test-dalga61: dalga61-resim-bulanik
dalga61-resim-bulanik:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_resim_bulanik_test.kem

.PHONY: dalga61-cerez
test-dalga61: dalga61-cerez
dalga61-cerez:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_cerez_test.kem

.PHONY: dalga61-gezin
test-dalga61: dalga61-gezin
dalga61-gezin:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_gezin_test.kem

.PHONY: dalga61-envanter
test-dalga61: dalga61-envanter
dalga61-envanter: dalga60-envanter
	@python3 -B tests/drivers/tarayici/yeniden.py

.PHONY: dalga61-butce
test-dalga61: dalga61-butce
dalga61-butce:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_butce_test.kem

.PHONY: dalga61-genis
test-dalga61: dalga61-genis
dalga61-genis:
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/t3_genis_test.kem
