ifndef DALGA110_DIL
DALGA110_DIL := 1
D110_ON := build/kemgu$(EXE) build/kdl_runtime.o
D110_KISA := calistir_std110 calistir_program110 calistir_kitap110 calistir_dilsinama110
D110_UZUN := calistir_std110_uzun calistir_program110_uzun calistir_kitap110_uzun calistir_dilsinama110_uzun
.PHONY: $(D110_KISA) $(D110_UZUN)
# Kök bu dosyayı yalnız sürücü alt yapımında yükler. Konak ve uzun
# şemsiyelerinin birer önkoşuluna bağlan, kökte ikinci takım tanımlama.
calistir_mmio_mock_test: $(D110_KISA)
dalga41-bosta: $(D110_UZUN)
kapi_sinifi_derleyici: $(D110_KISA)

calistir_std110: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110_std.py --kisa

calistir_std110_uzun: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110_std.py
	@python3 -B -X utf8 tools/derleme/dilsinama110_ek.py
	@python3 -B -X utf8 tools/derleme/dilsinama110_olcek.py
	@python3 -B -X utf8 tools/derleme/dilsinama110_kapsam.py

calistir_program110: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110_program.py

calistir_program110_uzun: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110_program.py --olc
	@python3 -B -X utf8 tools/derleme/dilsinama110_cekirdek.py

calistir_kitap110:
	@python3 -B -X utf8 tools/derleme/dilsinama110_kitap.py

calistir_kitap110_uzun: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110_kitap.py --kos

calistir_dilsinama110: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110.py

calistir_dilsinama110_uzun: $(D110_ON)
	@python3 -B -X utf8 tools/derleme/dilsinama110.py --uzun
endif
