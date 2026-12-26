ifndef DALGA107_DAHIL
DALGA107_DAHIL := 1

.PHONY: calistir_pxe107 calistir_uzun107 lint107
test_tumu: calistir_pxe107
test_dayaniklilik: calistir_uzun107
kapi_sinifi_x86-qemu: calistir_pxe107
kapi_sinifi_uzun-x86-qemu: calistir_uzun107

calistir_pxe107 calistir_uzun107: export KEMGU_ELF_ONBELLEK := 1
calistir_pxe107 calistir_uzun107: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o
	@$(D105_PY) tests/qemu/pxe107.py $(if $(filter calistir_uzun107,$@),--dakika 60)

lint: lint107
lint107:
	@git diff --check origin/main -- tests/qemu/*107* tests/drivers/mk/107-* test/kapi_haritasi.d/107-* docs/drivers/codex107_* tools/yuk/*107.py
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*107.py tools/yuk/*107.py
endif
