
.PHONY: dalga52-token _dalga52-token
dalga52-token:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-token

_dalga52-token: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/qemu/dalga52_kemgu_kahin.py build/$$d || exit $$?; \
	done

.PHONY: dalga52-denetle _dalga52-denetle
dalga52-denetle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-denetle

_dalga52-denetle: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_duzenle.py build/kemgu
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_duzenle.py build/codegen
