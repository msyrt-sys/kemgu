ifndef DALGA93_DAHIL
DALGA93_DAHIL := 1

.PHONY: egilim93
calistir_kabul_egilim: egilim93
egilim93:
	@python3 -B -X utf8 tools/kapi/konak.py konak tools/yuk tools/kosucu -- tests/drivers/egilim93_test.py

.PHONY: acilis93
test_dayaniklilik: acilis93
acilis93: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_acilis_olcum.sh --cift 20 --masa
.PHONY: kesinti93
calistir_bm_x86_acilis_suresi: kesinti93
kesinti93: $(X86_KAHIN_ON)
	@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		python3 -B -X utf8 tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/kesinti93.py; \
	else echo 'ATLANDI (QEMU veya OVMF yok): kesinti93'; fi

.PHONY: masa93_tohum
test_dayaniklilik: masa93_tohum
masa93_tohum: export H6_TOHUM ?= $(shell python3 -c "import secrets;print(secrets.randbits(32))")
masa93_tohum: export H6_KARE := 1
masa93_tohum: export H6_KAYIT := 1
masa93_tohum: export SURE_DK := 120
masa93_tohum: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools tools/codex tools/yuk -- tests/drivers/uart/dalga76.py --kip temel

.PHONY: arm93_kisa arm93_2s
calistir_arm_masa_eslik: arm93_kisa
test_dayaniklilik: arm93_2s
arm93_2s: ARM93_SURE := --dakika 120
arm93_kisa arm93_2s: calistir_kem_os_arm
	@python3 -B -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tools/codex tools tools/yuk -- tests/drivers/uart/arm93.py $(ARM93_SURE)
endif
