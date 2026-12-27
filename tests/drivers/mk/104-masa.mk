ifndef DALGA104_DAHIL
DALGA104_DAHIL := 1

.PHONY: calistir_arm_oturum104 calistir_ayar104 calistir_ag104 calistir_arm_sabotaj104 olcum104_iki_mimari lint104
test_tumu: calistir_arm_oturum104 calistir_ayar104 calistir_ag104
kapi_sinifi_arm-qemu: calistir_arm_oturum104
kapi_sinifi_x86-qemu: calistir_ayar104 calistir_ag104
test_surucu_genis: calistir_arm_sabotaj104 olcum104_iki_mimari

calistir_arm_oturum104 calistir_ayar104 calistir_ag104 calistir_arm_sabotaj104 olcum104_iki_mimari: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_oturum104 calistir_ayar104 calistir_ag104 calistir_arm_sabotaj104 olcum104_iki_mimari: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
calistir_arm_oturum104:
	@$(D102_ARM) tests/qemu/oturum104.py build/codegen$(EXE)
calistir_ayar104: $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/masa104.py build/codegen$(EXE)
calistir_ag104: $(X86_KAHIN_ON) tests/qemu/ag104.kem
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/ag104.py build/codegen$(EXE)
calistir_arm_sabotaj104: tests/qemu/ayar104.kem
	@$(D102_ARM) tests/qemu/sabotaj104.py build/codegen$(EXE)
olcum104_iki_mimari: $(X86_KAHIN_ON)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/olcum104.py build/codegen$(EXE)
program103_iki_mimari: tests/qemu/uyandir104.kem

lint: lint104
lint104:
	@git diff --check origin/main -- tests/qemu/*104* tests/drivers/mk/104-* test/kapi_haritasi.d/104-* docs/drivers/codex104_*
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*104.py tests/qemu/program103.py
endif

include tests/drivers/mk/105-oturum.mk
