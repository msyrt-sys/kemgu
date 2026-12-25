ifndef DALGA100_DAHIL
DALGA100_DAHIL := 1
D100_KONAK := python3 -B -u -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex --
D100_MASA := $(D100_KONAK) tests/qemu/masa100.py build/codegen$(EXE)

calistir_x86_masa100 calistir_x86_pencere100 calistir_x86_gop100 calistir_x86_kabuk100: export KEMGU_ELF_ONBELLEK := 1
.PHONY: calistir_x86_kabuk100
test_tumu: calistir_x86_kabuk100
kapi_sinifi_x86-qemu: calistir_x86_kabuk100
calistir_x86_kabuk100: $(X86_KAHIN_ON)
	@$(D100_KONAK) tests/qemu/kabuk100.py build/codegen$(EXE)

.PHONY: calistir_x86_masa100
test_tumu: calistir_x86_masa100
kapi_sinifi_x86-qemu: calistir_x86_masa100
calistir_x86_masa100: $(X86_KAHIN_ON)
	@$(D100_MASA)

.PHONY: calistir_x86_pencere100
test_surucu_genis: calistir_x86_pencere100
calistir_x86_pencere100: $(X86_KAHIN_ON)
	@$(D100_MASA) pencere

.PHONY: calistir_x86_gop100
test_surucu_genis: calistir_x86_gop100
calistir_x86_gop100: $(X86_KAHIN_ON)
	@$(D100_KONAK) tests/qemu/gop100.py build/codegen$(EXE)
	@$(D100_KONAK) tests/qemu/sabotaj100.py
endif
