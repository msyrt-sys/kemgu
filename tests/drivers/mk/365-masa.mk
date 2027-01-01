ifndef MASA365_DAHIL
MASA365_DAHIL := 1
.PHONY: calistir_ps2_halka365 calistir_kayit365 calistir_kayit365_sabotaj calistir_konak365_sabotaj
test_tumu: calistir_kayit365
kapi_sinifi_x86-qemu: calistir_kayit365
calistir_kayit365: export KEMGU_ELF_ONBELLEK := 1
calistir_kayit365: $(D111_ARM) $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE)
	@$(MKT_GEREK) komut:qemu-system-aarch64 komut:mke2fs komut:debugfs $(MKT_X86) $(MKT_ATLA); \
	  $(D111_X86) tests/qemu/kayit365.py build/codegen$(EXE)
# Halkanın kendi kaynağı konakta koşar, bozmaları aynı kapıdadır.
test_tumu: calistir_ps2_halka365
kapi_sinifi_diger: calistir_ps2_halka365
calistir_ps2_halka365: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/drivers/ps2/halka365.py build/codegen$(EXE) $(BUILD)/kdl_runtime.o
test_surucu_genis: calistir_kayit365_sabotaj
calistir_kayit365_sabotaj: $(D111_ARM) $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/sabotaj365.py build/codegen$(EXE)
# Yeşil sınamalar köprüde koşar. Burada korudukları kuralların her biri bozulur.
test_surucu_genis: calistir_konak365_sabotaj
calistir_konak365_sabotaj: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/drivers/uygulama/konak365_boz.py build/codegen$(EXE) $(BUILD)/kdl_runtime.o
endif
