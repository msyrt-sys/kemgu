ifndef DALGA107_DAHIL
DALGA107_DAHIL := 1

# QEMU yoksa konak.py derleyici ve önyükleme nesnelerini beklemeden bildirir.
D107_ON := $(if $(shell command -v qemu-system-x86_64 2>/dev/null),$(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o)

.PHONY: calistir_pxe107 calistir_uzun107 lint107
test_tumu: calistir_pxe107
test_dayaniklilik: calistir_uzun107
kapi_sinifi_x86-qemu: calistir_pxe107
kapi_sinifi_uzun-x86-qemu: calistir_uzun107

calistir_pxe107: D105_GIRDI := seri
calistir_pxe107 calistir_uzun107: export KEMGU_ELF_ONBELLEK := 1
calistir_pxe107 calistir_uzun107: $(D107_ON)
	@$(D105_PY) tests/qemu/pxe107.py $(if $(filter calistir_uzun107,$@),--dakika 60,--girdi $(D105_GIRDI))

.PHONY: calistir_gecikme107
test_tumu: calistir_gecikme107
kapi_sinifi_x86-qemu: calistir_gecikme107
calistir_gecikme107: export KEMGU_ELF_ONBELLEK := 1
calistir_gecikme107: $(D107_ON)
	@$(D105_PY) tests/qemu/gecikme107.py build/codegen$(EXE)

.PHONY: calistir_sabotaj107
test_surucu_genis: calistir_sabotaj107
kapi_sinifi_uzun-x86-qemu: calistir_sabotaj107
calistir_sabotaj107: export KEMGU_ELF_ONBELLEK := 1
calistir_sabotaj107: $(D107_ON)
	@$(D105_PY) tests/qemu/sabotaj107.py

lint: lint107
lint107:
	@git diff --check origin/main -- tests/qemu/*107* tests/drivers/mk/107-* test/kapi_haritasi.d/107-* docs/drivers/codex107_* tools/yuk/*107.py
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*107.py tools/yuk/*107.py
endif

include tests/drivers/mk/108-masa.mk
