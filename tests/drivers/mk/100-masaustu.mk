ifndef DALGA100_DAHIL
DALGA100_DAHIL := 1
D100_YOLLAR := tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex
D100_BETIK := python3 -B -u -X utf8 tools/kapi/konak.py
D100_KONAK := $(D100_BETIK) yalniz:x86_64 $(D100_YOLLAR) --
D100_MASA := $(D100_KONAK) tests/qemu/masa100.py build/codegen$(EXE)

calistir_x86_ayar100 calistir_x86_masa100 calistir_x86_pencere100 calistir_x86_gop100 calistir_x86_kabuk100: export KEMGU_ELF_ONBELLEK := 1
.PHONY: calistir_x86_kabuk100
test_tumu: calistir_x86_kabuk100
kapi_sinifi_x86-qemu: calistir_x86_kabuk100
calistir_x86_kabuk100: $(X86_KAHIN_ON)
	@$(D100_KONAK) tests/qemu/kabuk100.py build/codegen$(EXE)

.PHONY: calistir_x86_masa100
test_tumu: calistir_x86_masa100
kapi_sinifi_x86-qemu: calistir_x86_masa100
calistir_x86_masa100: $(X86_KAHIN_ON)
	@$(D100_MASA) $(if $(D100_GORSEL),--gorsel "$(D100_GORSEL)")

.PHONY: calistir_x86_ayar100
test_surucu_genis: calistir_x86_ayar100
calistir_x86_ayar100: $(X86_KAHIN_ON)
	@$(D100_MASA) ekran

.PHONY: calistir_x86_pencere100
test_surucu_genis: calistir_x86_pencere100
calistir_x86_pencere100: $(X86_KAHIN_ON)
	@$(D100_MASA) pencere

.PHONY: calistir_x86_klavye100 calistir_arm_masa100
test_surucu_genis: calistir_x86_klavye100 calistir_arm_masa100
calistir_x86_klavye100: export KEMGU_ELF_ONBELLEK := 1
calistir_x86_klavye100: $(X86_KAHIN_ON)
	@$(D100_MASA) klavye
calistir_arm_masa100: calistir_kem_os_arm
	@$(D100_BETIK) yalniz:aarch64 $(D100_YOLLAR) -- tests/qemu/arm100.py

.PHONY: calistir_x86_gop100
test_surucu_genis: calistir_x86_gop100
calistir_x86_gop100: $(X86_KAHIN_ON)
	@$(D100_KONAK) tests/qemu/gop100.py build/codegen$(EXE)

.PHONY: calistir_ekran100
test_tumu: calistir_ekran100
kapi_sinifi_diger: calistir_ekran100
calistir_ekran100:
	@$(D100_BETIK) konak $(D100_YOLLAR) -- tests/qemu/sabotaj100.py

.PHONY: calistir_x86_sabotaj100
test_surucu_genis: calistir_x86_sabotaj100
calistir_x86_sabotaj100: export KEMGU_ELF_ONBELLEK := 1
calistir_x86_sabotaj100: $(X86_KAHIN_ON)
	@$(D100_KONAK) tests/qemu/sabotaj100.py --onarim build/codegen$(EXE)

# Sürücü alt tarifindeki lint komutlarını ezmeden kök hedefe de bağla.
.PHONY: lint lint100
lint: lint100
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
lint100:
	+$(MAKE) -f Makefile lint100
else
lint100: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@git diff --check origin/main -- drivers/ekran test/kullanici test/ornekler tests/drivers tests/qemu tools/kapi docs/drivers/codex100_*
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*100.py tools/kapi/ekran100.py tools/kapi/python_paketleri.py
	@clang --target=x86_64-unknown-windows -ffreestanding -fno-builtin -Wall -Wextra -Werror -fsyntax-only tests/qemu/gop100.c
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/sarma100_test.kem
	@$(D100_BETIK) konak $(D100_YOLLAR) -- tests/qemu/sabotaj100.py --imlec
endif
include tests/drivers/mk/102-masaustu.mk
include tests/drivers/mk/240-masa.mk
endif
