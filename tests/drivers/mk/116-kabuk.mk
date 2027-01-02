ifndef DALGA116_DAHIL
DALGA116_DAHIL := 1
.PHONY: calistir_kabuk_eslik116 lint116
test_tumu: calistir_kabuk_eslik116
kapi_sinifi_x86-qemu: calistir_kabuk_eslik116
calistir_kabuk_eslik116: export KEMGU_ELF_ONBELLEK := 1
calistir_kabuk_eslik116: $(D111_ARM) $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) tests/qemu/surec108.kem
	@$(MKT_GEREK) komut:qemu-system-aarch64 $(MKT_X86) $(MKT_ATLA); \
	  $(D111_X86) tests/qemu/kabuk_eslik116.py build/codegen$(EXE)

lint: lint116
lint116:
	@git diff --check origin/main -- tests/qemu/*116* tests/drivers/mk/116-* test/kapi_haritasi.d/116-* docs/drivers/codex116_* tools/kosucu/genis116.py
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*116.py tools/kosucu/genis116.py
include tests/drivers/mk/365-masa.mk
endif
