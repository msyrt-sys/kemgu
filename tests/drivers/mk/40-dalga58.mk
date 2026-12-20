
.PHONY: dalga58-pxe _dalga58-pxe
dalga58-pxe:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga58-pxe: $(X86_KAHIN_ON)
	@python3 -B tests/drivers/uart/dalga58_pxe.py

.PHONY: dalga58-g6 _dalga58-g6
dalga58-g6:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga58-g6: $(X86_KAHIN_ON)
	@python3 -B tests/drivers/uart/dalga58_sablon.py
	@python3 -B tests/drivers/uart/dalga58_g6.py

# Dalga 58 denetimleri yalnız yerel QEMU, geçici imaj ve soket kullanır.
.PHONY: dalga58-yuzey _dalga58-yuzey test-dalga58
dalga58-yuzey:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga58-yuzey: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/yuzey_test.kem
	@python3 -B tests/drivers/ekran/guvensiz_test.py
	@python3 -B tools/kapi/guvensiz.py --derleyici build/codegen

test-dalga58: dalga58-pxe dalga58-g6 dalga58-yuzey calistir_dalga29_bmp \
              calistir_dalga35_resim dalga42-cizim dalga43-galeri dalga45-profil \
              calistir_dalga29_ciz calistir_dalga35_gezgin dalga51-acpi dalga56-oz dalga57-arm-oz
	+$(MAKE) -f tests/drivers/Makefile.drivers calistir_dalga31_x86 DALGA31_X86=yilan
	+$(MAKE) -f tests/drivers/Makefile.drivers calistir_dalga34_x86 DALGA34_X86=tablo_grafik

test-drivers: dalga58-pxe dalga58-g6 dalga58-yuzey
