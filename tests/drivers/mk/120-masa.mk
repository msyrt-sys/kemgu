ifndef DALGA120_DAHIL
DALGA120_DAHIL := 1
.PHONY: calistir_masa_kabul120 calistir_masa_omur120 masa_imaj120 lint120
test_tumu: calistir_masa_kabul120
kapi_sinifi_x86-qemu: calistir_masa_kabul120
test_dayaniklilik: calistir_masa_omur120
kapi_sinifi_uzun-x86-qemu: calistir_masa_omur120

D120_HEDEFLER := calistir_masa_kabul120 calistir_masa_omur120 masa_imaj120
$(D120_HEDEFLER): export KEMGU_ELF_ONBELLEK := 1
$(D120_HEDEFLER): $(D107_ON) tests/qemu/masa120.kem.in tests/qemu/gop120.kem.in tools/kosucu/masa120.py
calistir_masa_kabul120:
	@$(D105_PY) tests/qemu/kabul120.py
calistir_masa_omur120:
	@$(D105_PY) tests/qemu/kabul120.py --dakika 480

D120_DAKIKA ?= 0
D120_IMAJ ?= build/masa120
masa_imaj120:
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/kabul120.py --imaj "$(D120_IMAJ)" --sunucu "$(D120_SUNUCU)" --dakika "$(D120_DAKIKA)"

lint: lint120
lint120:
	@python3 -B tools/kosucu/genis120.py
	@python3 -B -Werror -c 'import pathlib,sys; [compile(pathlib.Path(p).read_bytes(),p,"exec") for p in sys.argv[1:]]' tests/qemu/*120.py tools/kosucu/*120.py
	@git diff --check origin/main -- tests/qemu/*120* tests/drivers/mk/120-* docs/drivers/codex120_* tools/kosucu/*120.py
endif

include tests/drivers/mk/127-gunluk.mk
