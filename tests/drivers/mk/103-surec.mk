ifndef DALGA103_DAHIL
DALGA103_DAHIL := 1

# Kök tarifin kaynak bağımlılıklarına ortak başlangıç ve mimari parçaları ekle.
D103_PROGRAM := $(patsubst test/kullanici/%.kem,%.elf,$(wildcard test/kullanici/*.kem))
$(addprefix $(BUILD)/kullanici/,$(D103_PROGRAM)) $(addprefix $(BUILD)/kullanici/self/,$(D103_PROGRAM)): $(wildcard runtime/kullanici/x86_64/parcalar/*.kem runtime/kullanici/ortak/*.kem)

.PHONY: calistir_arm_surec103 calistir_arm_masa103 calistir_arm_sabotaj103 program103_iki_mimari lint103
test_tumu: calistir_arm_surec103 calistir_arm_masa103
kapi_sinifi_arm-qemu: calistir_arm_surec103 calistir_arm_masa103
test_surucu_genis: calistir_arm_sabotaj103
# İki mimarinin konuk derleyicileri ve süreli iş yükleri soğukta on dakikayı aşabilir.
test_dayaniklilik: program103_iki_mimari

calistir_arm_surec103 calistir_arm_masa103 calistir_arm_sabotaj103 program103_iki_mimari: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_surec103 calistir_arm_masa103 calistir_arm_sabotaj103 program103_iki_mimari: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
calistir_arm_surec103:
	@$(D102_ARM) tests/qemu/surec103.py build/codegen$(EXE)
calistir_arm_masa103:
	@$(D102_ARM) tests/qemu/masa103.py build/codegen$(EXE) acilis klavye dosya izle pencere
calistir_arm_sabotaj103:
	@$(D102_ARM) tests/qemu/sabotaj103.py build/codegen$(EXE)
program103_iki_mimari: $(X86_KAHIN_ON)
	@$(D102_ARM) tests/qemu/program103.py build/codegen$(EXE)

lint: lint103
lint103:
	@git diff --check origin/main -- tests/qemu/*103* tests/drivers/mk/103-* test/kapi_haritasi.d/103-* docs/drivers/codex103_*
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*103.py
endif

include tests/drivers/mk/104-masa.mk
