ifndef DALGA102_DAHIL
DALGA102_DAHIL := 1
D102_KONAK := python3 -B -u -X utf8 tools/kapi/konak.py
D102_YOLLAR := tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex
D102_ARM := $(D102_KONAK) yalniz:aarch64 $(D102_YOLLAR) --
D102_KABUK := $(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/kabuk102.py build/codegen$(EXE)

.PHONY: calistir_arm_masa102 calistir_arm_yigin102 calistir_kabuk102 calistir_arm_sabotaj102
test_tumu: calistir_arm_masa102 calistir_arm_yigin102 calistir_kabuk102
kapi_sinifi_arm-qemu: calistir_arm_masa102 calistir_arm_yigin102
kapi_sinifi_x86-qemu: calistir_kabuk102
calistir_arm_masa102: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/masa102.py $(if $(D102_GORSEL),--gorsel "$(D102_GORSEL)")
calistir_arm_yigin102: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(BUILD)/kem_user.elf tests/qemu/masa102_el0.kem
	@$(D102_ARM) tests/qemu/yigin102.py
calistir_kabuk102: export KEMGU_ELF_ONBELLEK := 1
calistir_kabuk102: calistir_kem_os_arm $(X86_KAHIN_ON)
	@$(D102_KABUK)

test_surucu_genis: calistir_arm_sabotaj102
calistir_arm_sabotaj102: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/sabotaj102.py

.PHONY: masa102_8s
test_dayaniklilik: masa102_8s
masa102_8s: calistir_kem_os_arm
	@$(D102_ARM) tests/qemu/masa102.py pencere --sure 28800

.PHONY: lint102
lint: lint102
lint102:
	@git diff --check origin/main -- tests/qemu/*102* tests/drivers/mk/102-* test/kapi_haritasi.d/102-* docs/drivers/codex102_*
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*102.py tests/qemu/bm_istisna.py
endif
include tests/drivers/mk/103-surec.mk
