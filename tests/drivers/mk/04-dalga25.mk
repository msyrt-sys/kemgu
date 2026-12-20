
DALGA25_KAPI ?= gecmis
.PHONY: calistir_dalga25 _calistir_dalga25
calistir_dalga25:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga25; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): Dalga 25 $(DALGA25_KAPI)'; \
	fi

_calistir_dalga25: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga25_kapi.sh "$(DALGA25_KAPI)"
