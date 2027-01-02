ifndef SSH56_DAHIL
SSH56_DAHIL := 1
.PHONY: calistir_ssh56
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Uretim SSH istemcisi konakta, sunucular (Paramiko ve sshd) 127.0.0.1'de. 400 sn yalniz asilma bekcisi.
calistir_ssh56: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(wildcard tests/ssh56/*) drivers/ag/ssh_konak.kem \
        drivers/ag/ssh_konak_ozet.kem drivers/ag/ssh.kem \
        drivers/ag/ssh_anahtar.kem $(wildcard runtime/kullanici/ortak/kem_ssh_*.kem) test/kullanici/ssh.kem
	@timeout 400 $(D102_KONAK) konak $(D102_YOLLAR) -- tests/ssh56/kapi.py
else
calistir_ssh56:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
