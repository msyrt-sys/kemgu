ifndef DALGA112_DAHIL
DALGA112_DAHIL := 1
.PHONY: calistir_olcum112 lint112
kapi_sinifi_derleyici: calistir_olcum112
test_tumu: calistir_olcum112
calistir_olcum112: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tools/derleme/kapi112.py

# Uzun oturumun mevcut 512 MiB / tek konuk yuvasını sırayla kullan.
.PHONY: omur112
calistir_oturum111: omur112
omur112: export KEMGU_ELF_ONBELLEK := 1
omur112: $(D111_ARM) $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/omur112.py aarch64
	@$(D111_X86) tests/qemu/omur112.py x86_64

lint: lint112
lint112:
	@git diff --check origin/main -- test/dilsinama tools/derleme/*112.py tests/qemu/*112.py tests/drivers/mk/112-* docs/drivers/codex112_*
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tools/derleme/*112.py tests/qemu/*112.py
endif

include tests/drivers/mk/116-kabuk.mk
include tests/drivers/mk/121-oneri.mk
