ifndef DALGA117_DAHIL
DALGA117_DAHIL := 1
.PHONY: calistir_masa_eslik117 lint117
test_tumu: calistir_masa_eslik117
kapi_sinifi_x86-qemu: calistir_masa_eslik117
calistir_masa_eslik117: export KEMGU_ELF_ONBELLEK := 1
calistir_masa_eslik117: calistir_kem_os_arm $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/masa117.py

.PHONY: calistir_basamak117
test_dayaniklilik: calistir_basamak117
kapi_sinifi_uzun-x86-qemu: calistir_basamak117
calistir_basamak117: export KEMGU_ELF_ONBELLEK := 1
calistir_basamak117: calistir_kem_os_arm $(D107_ON)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/basamak117.py

.PHONY: calistir_dosya_parca117
test_tumu: calistir_dosya_parca117
kapi_sinifi_x86-qemu: calistir_dosya_parca117
calistir_dosya_parca117: export KEMGU_ELF_ONBELLEK := 1
calistir_dosya_parca117: calistir_kem_os_arm $(X86_KAHIN_ON)
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/parca117.py

lint: lint117
lint117:
	@git diff --check origin/main -- tests/qemu/*117* tests/drivers/mk/117-* docs/drivers/codex117_*
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*117.py
endif

include tests/drivers/mk/120-masa.mk
