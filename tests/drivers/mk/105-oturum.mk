ifndef DALGA105_DAHIL
DALGA105_DAHIL := 1

.PHONY: calistir_betik105 lint105
test_tumu: calistir_betik105
kapi_sinifi_x86-qemu: calistir_betik105
D105_PY := $(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) --
calistir_betik105: export KEMGU_ELF_ONBELLEK := 1
calistir_betik105: calistir_kem_os_arm $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/betik105.py build/codegen$(EXE) aarch64
	@$(D105_PY) tests/qemu/betik105.py build/codegen$(EXE) x86_64

.PHONY: calistir_ag105
test_tumu: calistir_ag105
kapi_sinifi_x86-qemu: calistir_ag105
calistir_ag105: export KEMGU_ELF_ONBELLEK := 1
calistir_ag105: calistir_kem_os_arm $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) tests/qemu/ag105.kem
	@$(D102_ARM) tests/qemu/ag105.py build/codegen$(EXE) aarch64
	@$(D105_PY) tests/qemu/ag105.py build/codegen$(EXE) x86_64

calistir_arm_masa102 masa102_8s: export KEMGU_ELF_ONBELLEK := 1
masa102_8s calistir_arm_masa_eslik arm93_kisa: $(BUILD)/codegen$(EXE)

# Eski RAMFB piksel ve aygıt deneyleri tek başına masaüstü eşliği sayılmaz.
# Bu kapılar her çağrıda üretim çekirdeğinin EL0 senaryolarını da ister.
calistir_arm_masa_eslik: calistir_arm_masa103 calistir_arm_oturum104
calistir_arm_masa100: $(BUILD)/codegen$(EXE)
calistir_arm_masa100: export KEMGU_ELF_ONBELLEK := 1
calistir_x86_masaustu_pxe: $(BUILD)/kdl_runtime.o

.PHONY: calistir_arm_smp105
test_tumu: calistir_arm_smp105
kapi_sinifi_arm-qemu: calistir_arm_smp105
calistir_arm_smp105: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_smp105: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/smp105.kem
	@$(D102_ARM) tests/qemu/smp105.py build/codegen$(EXE)

# Uzun kapılar kısa takımın zamanlayıcısına girmez. Tek konukla sırayla çalışırlar.
.PHONY: calistir_arm_sabotaj105 calistir_omur105 calistir_omur105_8s
test_surucu_genis: calistir_arm_sabotaj105
test_dayaniklilik: calistir_omur105 calistir_omur105_8s
kapi_sinifi_uzun-arm-qemu: calistir_arm_sabotaj105
kapi_sinifi_uzun-x86-qemu: calistir_omur105 calistir_omur105_8s
calistir_arm_sabotaj105 calistir_omur105 calistir_omur105_8s: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_sabotaj105 calistir_omur105 calistir_omur105_8s: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
calistir_arm_sabotaj105:
	@$(D102_ARM) tests/qemu/sabotaj105.py build/codegen$(EXE)
D105_GIRDI ?= qmp
D105_SURE ?= 7200
calistir_omur105_8s: D105_SURE := 28800
calistir_omur105 calistir_omur105_8s: $(X86_KAHIN_ON)
	@$(D102_ARM) tests/qemu/omur105.py build/codegen$(EXE) aarch64 --sure $(D105_SURE)
	@$(D105_PY) tests/qemu/omur105.py build/codegen$(EXE) x86_64 --sure $(D105_SURE) --girdi $(D105_GIRDI)

.PHONY: calistir_surum105 calistir_sftp105
test_tumu: calistir_surum105
kapi_sinifi_diger: calistir_surum105
calistir_surum105:
	@python3 -B tools/kapi/surum105.py

test_surucu_genis: calistir_sftp105
kapi_sinifi_uzun-x86-qemu: calistir_sftp105
calistir_sftp105: export KEMGU_ELF_ONBELLEK := 1
calistir_sftp105: calistir_kem_os_arm $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) tests/qemu/sftp105.kem
	@$(D105_PY) tests/qemu/sftp105.py build/codegen$(EXE)

lint: lint105
lint105:
	@git diff --check origin/main -- tests/qemu/*105* tests/drivers/mk/105-* test/kapi_haritasi.d/105-* docs/drivers/codex105_*
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*105.py

include tests/drivers/mk/106-telefon.mk
endif
