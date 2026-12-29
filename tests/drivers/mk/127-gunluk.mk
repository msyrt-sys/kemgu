ifndef DALGA127_DAHIL
DALGA127_DAHIL := 1
.PHONY: calistir_gunluk_konak127
test_tumu: calistir_gunluk_konak127
kapi_sinifi_diger: calistir_gunluk_konak127
calistir_gunluk_konak127: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -B -X utf8 tests/drivers/gunluk127/konak.py

.PHONY: calistir_gunluk_masa127 calistir_gunluk_omur127
test_tumu: calistir_gunluk_masa127
kapi_sinifi_x86-qemu: calistir_gunluk_masa127
test_dayaniklilik: calistir_gunluk_omur127
kapi_sinifi_uzun-x86-qemu: calistir_gunluk_omur127
D127_KOS := $(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) tests/drivers/gunluk127 -- tests/qemu/gunluk127.py
calistir_gunluk_masa127 calistir_gunluk_omur127: export KEMGU_ELF_ONBELLEK := 1
calistir_gunluk_masa127 calistir_gunluk_omur127: calistir_kem_os_arm $(X86_KAHIN_ON) tests/qemu/gunluk127_yaz.kem
calistir_gunluk_masa127:
	@$(D127_KOS)
calistir_gunluk_omur127:
	@$(D127_KOS) --uzun
.PHONY: lint127
lint: lint127
lint127:
	@python3 -B -Werror -c 'import pathlib,sys; [compile(pathlib.Path(p).read_bytes(),p,"exec") for p in sys.argv[1:]]' tests/qemu/gunluk127.py tests/drivers/gunluk127/*.py tools/codex/envanter127.py
	@git diff --check origin/main -- tests/drivers/gunluk127 tests/qemu/gunluk127* tests/drivers/mk/127-* docs/drivers/codex127_* tools/codex/envanter127.py
endif
