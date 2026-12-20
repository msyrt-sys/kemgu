
.PHONY: dalga52-yedek _dalga52-yedek
dalga52-yedek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-yedek

_dalga52-yedek: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/drivers/disk/dalga52_yedek_qemu.py build/$$d --kesinti || exit $$?; \
	done

.PHONY: dalga52-zamanli-yedek _dalga52-zamanli-yedek
dalga52-zamanli-yedek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-zamanli-yedek

_dalga52-zamanli-yedek: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  for kip in gunluk haftalik; do \
	    python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/drivers/disk/dalga52_zamanli_yedek.py build/$$d $$kip || exit $$?; \
	  done; \
	done

.PHONY: dalga52-baslangic _dalga52-baslangic
dalga52-baslangic:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-baslangic

_dalga52-baslangic: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_baslangic.py build/$$d || exit $$?; \
	done

.PHONY: dalga52-betik-iz _dalga52-betik-iz
test-drivers: dalga52-betik-iz
dalga52-betik-iz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-betik-iz

_dalga52-betik-iz: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/qemu/dalga31_betik_kahin.py --derleyici build/$$d || exit $$?; \
	done

.PHONY: dalga52-betik-tab _dalga52-betik-tab
test-drivers: dalga52-betik-tab
dalga52-betik-tab:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-betik-tab

_dalga52-betik-tab: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/qemu/dalga35_tab_kahin.py --derleyici build/$$d || exit $$?; \
	done

.PHONY: dalga52-arama _dalga52-arama
test-drivers: dalga52-arama
dalga52-arama:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-arama

_dalga52-arama: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_arama.py build/$$d || exit $$?; \
	done

.PHONY: dalga52-son-dosyalar _dalga52-son-dosyalar
test-drivers: dalga52-son-dosyalar
dalga52-son-dosyalar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-son-dosyalar

_dalga52-son-dosyalar: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_son_dosyalar.py build/$$d || exit $$?; \
	done

.PHONY: dalga52-png-pano _dalga52-png-pano
test-drivers: dalga52-png-pano
dalga52-png-pano:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga52-png-pano

_dalga52-png-pano: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk -- tests/qemu/dalga52_png_pano.py build/$$d || exit $$?; \
	done
