ifndef DALGA115_DAHIL
DALGA115_DAHIL := 1

.PHONY: calistir_arm_uyku115 calistir_gecis115
test_dayaniklilik: calistir_arm_uyku115 calistir_gecis115
kapi_sinifi_uzun-arm-qemu: calistir_arm_uyku115
kapi_sinifi_uzun-x86-qemu: calistir_gecis115
calistir_arm_uyku115: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/uyku115.py sonra
	@$(D102_ARM) tests/qemu/uyku115.py sabotaj
calistir_gecis115: export KEMGU_ELF_ONBELLEK := 1
calistir_gecis115: $(X86_KAHIN_ON)
	@$(D105_PY) tests/qemu/gecis115.py

.PHONY: calistir_arm_yas115 lint115
test_dayaniklilik: calistir_arm_yas115
kapi_sinifi_uzun-arm-qemu: calistir_arm_yas115
calistir_arm_yas115: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/arm115.py uzun
	@$(D102_ARM) tests/qemu/arm115.py kontrol

lint: lint115
lint115:
	@git diff --check origin/main -- tests/qemu/*115* tests/drivers/mk/115-* test/kapi_haritasi.d/115-* docs/drivers/codex115_*
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*115.py
	@cc -Wall -Wextra -Werror -fsyntax-only tests/qemu/say115.c
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/saat115.py --denetle
endif

include tests/drivers/mk/117-eslik.mk
