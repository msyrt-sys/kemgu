# Dosya sistemi ve disk onarımları: gerçek sürücü konakta, bağımsız okuyucu ve fsck ile (D-1855 ve sonrası).
# calistir_surucu_konak şemsiyesiyle tam takımda koşar. --boz her onarımı geçici kopyada bozup kırmızı ister.
ifndef FSONARIM330_DAHIL
FSONARIM330_DAHIL := 1
.PHONY: calistir_fsonarim330
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_fsonarim330: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        $(wildcard tests/fsonarim330/*) $(wildcard drivers/fs/*.kem) drivers/ahci/cekirdek.kem drivers/blok/raid1.kem \
        test/ornekler/kem_os_vfs_ortak.kem
	@python3 -B -X utf8 tools/kapi/gerek.py $@ komut:clang komut:fsck.fat komut:mke2fs komut:debugfs komut:e2fsck \
	  || { rc=$$?; [ $$rc = 3 ] && exit 0; exit $$rc; }; \
	  python3 -B -u -X utf8 tests/fsonarim330/kapi.py --boz
else
calistir_fsonarim330:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
