# Sürücü alt yapımında calistir_std113 üzerinden konak kapısına katılır.
.PHONY: dosya119
calistir_std113: dosya119
dosya119: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tools/derleme/dosya119.py

# İki konuğu sırayla çalıştır. Tek başına çağrı için iki Makefile gerekir.
.PHONY: qemu-dosya119
qemu-dosya119: calistir_kem_os_arm $(X86_KAHIN_ON)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/drivers/dosya119.py
