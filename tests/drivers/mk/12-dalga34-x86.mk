
DALGA34_X86 ?= gzip
.PHONY: calistir_dalga34_x86 _calistir_dalga34_x86
calistir_dalga34_x86:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga34_x86

_calistir_dalga34_x86: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga34_x86.sh "$(DALGA34_X86)"
