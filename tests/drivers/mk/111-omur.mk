ifndef DALGA111_OMUR_DAHIL
DALGA111_OMUR_DAHIL := 1
D111_KISA := calistir_bellek111 calistir_kapanis111
D111_UZUN := calistir_bellek111_uzun calistir_kapanis111_uzun calistir_oturum111
D111_X86 := $(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) --
D111_ARM := $(if $(shell command -v qemu-system-aarch64 2>/dev/null),calistir_kem_os_arm)

.PHONY: $(D111_KISA) $(D111_UZUN) lint111
test_tumu: $(D111_KISA)
test_dayaniklilik: $(D111_UZUN)
kapi_sinifi_x86-qemu: calistir_bellek111 calistir_kapanis111
kapi_sinifi_uzun-x86-qemu: calistir_bellek111_uzun calistir_kapanis111_uzun calistir_oturum111

$(D111_KISA) $(D111_UZUN): export KEMGU_ELF_ONBELLEK := 1
$(D111_KISA) $(D111_UZUN): $(D111_ARM) $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE)
calistir_bellek111: D111_ORNEK := --adet 16 --ad nc ssh duzenle
calistir_bellek111 calistir_bellek111_uzun:
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/bekle111.py $(if $(filter calistir_bellek111,$@),--sanal)
	@$(D102_ARM) tests/qemu/bellek111.py aarch64 $(D111_ORNEK)
	@$(D111_X86) tests/qemu/bellek111.py x86_64 $(D111_ORNEK)
calistir_kapanis111: D111_BAG := --adet 48
calistir_kapanis111 calistir_kapanis111_uzun:
	@$(D102_ARM) tests/qemu/kapanis111.py aarch64 $(D111_BAG)
	@$(D111_X86) tests/qemu/kapanis111.py x86_64 $(D111_BAG)
calistir_oturum111:
	@$(D102_ARM) tests/qemu/oturum111.py aarch64
	@$(D111_X86) tests/qemu/oturum111.py x86_64

lint: lint111
lint111:
	@git diff --check origin/main -- tests/qemu/*111* tests/drivers/mk/111-* test/kapi_haritasi.d/111-* docs/drivers/codex111_*
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*111.py
endif

include tests/drivers/mk/112-olcum.mk
