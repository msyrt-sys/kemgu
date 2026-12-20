
.PHONY: dalga41-kur _dalga41-kur dalga41-kur-saglamlik _dalga41-kur-saglamlik
dalga41-kur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-kur

_dalga41-kur: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga41-ag-kur _dalga41-ag-kur
dalga41-ag-kur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-ag-kur

_dalga41-ag-kur: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_ag_kur_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga41-sifreli-kur _dalga41-sifreli-kur
dalga41-sifreli-kur:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-sifreli-kur

_dalga41-sifreli-kur: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_sifreli_kur_qemu.py "build/$$d" || exit $$?; \
	done

dalga41-kur-saglamlik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-kur-saglamlik

_dalga41-kur-saglamlik: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --saglamlik || exit $$?; \
	done

.PHONY: dalga41-ayarlar _dalga41-ayarlar
dalga41-ayarlar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-ayarlar

_dalga41-ayarlar: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/ayarlar_test.kem
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --ayarlar || exit $$?; \
	done

.PHONY: dalga41-ayar-duzenle _dalga41-ayar-duzenle
dalga41-ayar-duzenle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-ayar-duzenle

_dalga41-ayar-duzenle: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/ayarlar_test.kem
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --ayar-duzenle || exit $$?; \
	done

.PHONY: dalga41-kalici _dalga41-kalici
dalga41-kalici:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-kalici

_dalga41-kalici: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  for tur in nvme sata; do \
	    python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --kalici "$$tur" || exit $$?; \
	  done; \
	done

DALGA41_GUC_KES_ADET ?= 50
.PHONY: dalga41-guc-kes _dalga41-guc-kes
dalga41-guc-kes:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-guc-kes

_dalga41-guc-kes: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --guc-kes "$(DALGA41_GUC_KES_ADET)" || exit $$?; \
	done

.PHONY: dalga41-paket dalga41-yayinci-esp _dalga41-yayinci-esp
dalga41-paket: dalga39-derleyiciler
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/disk/guncelleme_test.kem
	@python3 -B tests/drivers/disk/dalga41_paket_kahin.py

dalga41-yayinci-esp:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-yayinci-esp

_dalga41-yayinci-esp: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --yayinci-esp || exit $$?; \
	done

.PHONY: dalga41-guncelle _dalga41-guncelle
dalga41-guncelle:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-guncelle

_dalga41-guncelle: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_guncel_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga41-ab _dalga41-ab
dalga41-ab:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-ab

_dalga41-ab: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_guncel_qemu.py "build/$$d" --geri-donus || exit $$?; \
	done

.PHONY: dalga41-kanal _dalga41-kanal
dalga41-kanal:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-kanal

_dalga41-kanal: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_guncel_qemu.py "build/$$d" --kanal || exit $$?; \
	done

.PHONY: dalga41-yedek _dalga41-yedek dalga41-ek-kapilari
dalga41-yedek:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-yedek

_dalga41-yedek: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_yedek_qemu.py "build/$$d" || exit $$?; \
	done

test-drivers: dalga41-ek-kapilari
dalga41-ek-kapilari:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-ag-kur _dalga41-kanal _dalga41-sifreli-kur _dalga41-yedek; \
	else \
	  echo 'ATLANDI (QEMU veya OVMF yok): Dalga 41 ek kapıları'; \
	fi

.PHONY: dalga41-oturum _dalga41-oturum
dalga41-oturum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-oturum

_dalga41-oturum: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/ayarlar_test.kem
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  for kip in --oturum --masa-oturum; do \
	    python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" "$$kip" || exit $$?; \
	  done; \
	done

DALGA41_DURUM_ORNEK ?= 32
.PHONY: dalga41-durum _dalga41-durum
dalga41-durum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-durum

_dalga41-durum: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --durum "$(DALGA41_DURUM_ORNEK)" || exit $$?; \
	done

.PHONY: dalga41-kapanis _dalga41-kapanis
dalga41-kapanis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-kapanis

_dalga41-kapanis: $(X86_KAHIN_ON)
	@for d in kemgu$(EXE) codegen$(EXE); do \
	  python3 -B tests/drivers/disk/dalga41_kur_qemu.py "build/$$d" --kapanis || exit $$?; \
	done

.PHONY: dalga41-uzun _dalga41-uzun _dalga41-uzun-c _dalga41-uzun-self
dalga41-uzun:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-uzun

_dalga41-uzun: _dalga41-uzun-c _dalga41-uzun-self

_dalga41-uzun-c: $(X86_KAHIN_ON)
	python3 -B tests/drivers/disk/dalga41_uzun_qemu.py "build/kemgu$(EXE)" build/dalga41/uzun14-c.jsonl

_dalga41-uzun-self: $(X86_KAHIN_ON)
	python3 -B tests/drivers/disk/dalga41_uzun_qemu.py "build/codegen$(EXE)" build/dalga41/uzun14-self.jsonl

# Altı saatlik gerçek zaman kapısı ayrı çağrılır.
.PHONY: dalga41-bosta _dalga41-bosta _dalga41-bosta-c _dalga41-bosta-self
dalga41-bosta:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga41-bosta

_dalga41-bosta: _dalga41-bosta-c _dalga41-bosta-self

_dalga41-bosta-c: $(X86_KAHIN_ON)
	python3 -B tests/drivers/disk/dalga41_bosta_qemu.py "build/kemgu$(EXE)" build/dalga41/bosta15-c.jsonl

_dalga41-bosta-self: $(X86_KAHIN_ON)
	python3 -B tests/drivers/disk/dalga41_bosta_qemu.py "build/codegen$(EXE)" build/dalga41/bosta15-self.jsonl

dalga39-gcm: dalga39-derleyiciler
	python3 tests/drivers/kripto/dalga39_gcm_kahin.py
