
.PHONY: test-dalga61
test-drivers: test-dalga61

.PHONY: dalga61-stil
test-dalga61: dalga61-stil

.PHONY: dalga61-dis
test-dalga61: dalga61-dis

.PHONY: dalga61-qemu _dalga61-qemu dalga61-ek _dalga61-ek
test-dalga61: dalga61-qemu dalga61-ek
dalga61-qemu dalga61-ek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_dalga61-qemu: DALGA61_QEMU := stil gonder alan resim cerez gezin
_dalga61-ek: DALGA61_QEMU := yazi genis yer bozuk
_dalga61-qemu _dalga61-ek: $(X86_KAHIN_ON)
	@for kip in $(DALGA61_QEMU); do KEMGU_ELF_ONBELLEK=1 python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/dalga61.py build/codegen$(EXE) $$kip || exit $$?; done

.PHONY: dalga61-bulanik
test-dalga61: dalga61-bulanik

.PHONY: dalga61-form
test-dalga61: dalga61-form

.PHONY: dalga61-gonder
test-dalga61: dalga61-gonder

.PHONY: dalga61-alan
test-dalga61: dalga61-alan

.PHONY: dalga61-resim
test-dalga61: dalga61-resim

.PHONY: dalga61-resim-bulanik
test-dalga61: dalga61-resim-bulanik

.PHONY: dalga61-cerez
test-dalga61: dalga61-cerez

.PHONY: dalga61-gezin
test-dalga61: dalga61-gezin

.PHONY: dalga61-envanter
test-dalga61: dalga61-envanter
dalga61-envanter: dalga60-envanter
	@python3 -B tests/drivers/tarayici/yeniden.py

.PHONY: dalga61-butce
test-dalga61: dalga61-butce

.PHONY: dalga61-genis
test-dalga61: dalga61-genis
