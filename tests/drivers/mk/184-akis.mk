# 179 gibi, takımda ARM imajını yalnız ARM kapısı üretsin.
ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
calistir_seri_qmp: calistir_akis184
endif
ifndef AKIS184_DAHIL
AKIS184_DAHIL := 1
.PHONY: calistir_akis184 akis184_arm akis184_x86
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_akis184: akis184_x86
ifneq ($(MAKECMDGOALS),calistir_seri_qmp)
calistir_akis184: akis184_arm
endif
calistir_arm_masa103: akis184_arm
akis184_arm akis184_x86: export KEMGU_ELF_ONBELLEK := 1
akis184_arm akis184_x86 calistir_x86_surucu_seri: tests/qemu/akis184_yaz.kem tests/qemu/akis184_yer.kem tests/qemu/ir_masa_arm.kem
akis184_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/akis184.py --mimari arm
akis184_x86: $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/akis184.py --mimari x86
else
calistir_akis184 akis184_arm akis184_x86:
	+$(MAKE) -f Makefile $@
endif
endif
