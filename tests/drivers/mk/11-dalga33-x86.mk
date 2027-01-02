
DALGA33_X86 ?= 9p sifreli sifreli_fat
.PHONY: calistir_dalga33_x86 _calistir_dalga33_x86
calistir_dalga33_x86:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga33_x86; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): Dalga 33 x86'; \
	fi

_calistir_dalga33_x86: $(X86_KAHIN_ON)
	@for s in $(DALGA33_X86); do bash tests/drivers/dalga33_x86.sh "$$s" || exit $$?; done
