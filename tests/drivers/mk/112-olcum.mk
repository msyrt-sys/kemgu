ifndef DALGA112_DAHIL
DALGA112_DAHIL := 1
.PHONY: calistir_olcum112 lint112
kapi_sinifi_derleyici: calistir_olcum112
test_tumu: calistir_olcum112
calistir_olcum112: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tools/derleme/kapi112.py

lint: lint112
lint112:
	@git diff --check origin/main -- test/dilsinama tools/derleme/*112.py tests/qemu/*112.py tests/drivers/mk/112-* docs/drivers/codex112_*
	@python3 -B -Werror -c 'import pathlib, sys; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tools/derleme/*112.py tests/qemu/*112.py
endif
