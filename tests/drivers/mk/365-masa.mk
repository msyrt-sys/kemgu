ifndef MASA365_DAHIL
MASA365_DAHIL := 1
.PHONY: calistir_kayit365 calistir_kayit365_sabotaj
test_tumu: calistir_kayit365
kapi_sinifi_x86-qemu: calistir_kayit365
calistir_kayit365: export KEMGU_ELF_ONBELLEK := 1
calistir_kayit365: $(D111_ARM) $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE)
	@$(MKT_GEREK) komut:qemu-system-aarch64 komut:mke2fs komut:debugfs $(MKT_X86) $(MKT_ATLA); \
	  $(D111_X86) tests/qemu/kayit365.py build/codegen$(EXE)
test_surucu_genis: calistir_kayit365_sabotaj
calistir_kayit365_sabotaj: $(D111_ARM) $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/sabotaj365.py build/codegen$(EXE)
endif
