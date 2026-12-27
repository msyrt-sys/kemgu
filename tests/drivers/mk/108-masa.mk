ifndef DALGA108_DAHIL
DALGA108_DAHIL := 1
D108_ARM := $(if $(shell command -v qemu-system-aarch64 2>/dev/null),calistir_kem_os_arm $(BUILD)/codegen$(EXE))
D108_KISA := calistir_masa108 calistir_arm_surec108
D108_UZUN := calistir_saat108 calistir_ilk108 calistir_sabotaj108 calistir_arm_sabotaj108

.PHONY: $(D108_KISA) $(D108_UZUN) lint108
$(D108_KISA) $(D108_UZUN): export KEMGU_ELF_ONBELLEK := 1
test_tumu: $(D108_KISA)
test_dayaniklilik: $(D108_UZUN)
kapi_sinifi_x86-qemu: calistir_masa108
kapi_sinifi_arm-qemu: calistir_arm_surec108
kapi_sinifi_uzun-x86-qemu: calistir_saat108 calistir_ilk108 calistir_sabotaj108
kapi_sinifi_uzun-arm-qemu: calistir_arm_sabotaj108

calistir_masa108 calistir_saat108: $(D107_ON)
	@$(D105_PY) tests/qemu/masa108.py $(if $(filter calistir_saat108,$@),--gen 1024 --sure 3600)
calistir_ilk108: $(D107_ON)
	@$(D105_PY) tests/qemu/ilk108.py
calistir_arm_surec108: $(D108_ARM)
	@$(D102_ARM) tests/qemu/surec108.py --adet 200 --derleyici build/codegen$(EXE)
calistir_sabotaj108: $(D107_ON)
	@$(D105_PY) tests/qemu/sabotaj108.py x86_64 build/codegen$(EXE)
calistir_arm_sabotaj108: $(D108_ARM)
	@$(D102_ARM) tests/qemu/sabotaj108.py aarch64 build/codegen$(EXE)

lint: lint108
lint108:
	@git diff --check origin/main -- tests/qemu/*108* tests/drivers/mk/108-* test/kapi_haritasi.d/108-* docs/drivers/codex108_* tools/yuk/*108.py tools/kosucu/genis108.py
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*108.py tools/yuk/*108.py tools/kosucu/genis108.py
endif

include tests/drivers/mk/109-kabul.mk
