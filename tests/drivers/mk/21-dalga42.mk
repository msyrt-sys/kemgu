
.PHONY: dalga42-odak _dalga42-odak dalga42-islemler _dalga42-islemler dalga42-cizim _dalga42-cizim dalga42-acilis _dalga42-acilis dalga42-cubuk _dalga42-cubuk dalga42-menu _dalga42-menu dalga42-duvar _dalga42-duvar dalga42-dosyalar _dalga42-dosyalar dalga42-belgeler _dalga42-belgeler dalga42-pano _dalga42-pano dalga42-surukle _dalga42-surukle dalga42-bildirim _dalga42-bildirim dalga42-erisim _dalga42-erisim
dalga42-odak dalga42-islemler dalga42-cizim dalga42-acilis dalga42-cubuk dalga42-menu dalga42-duvar dalga42-dosyalar dalga42-belgeler dalga42-pano dalga42-surukle dalga42-bildirim dalga42-erisim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_dalga42-odak _dalga42-islemler _dalga42-cizim _dalga42-acilis _dalga42-cubuk _dalga42-menu _dalga42-duvar _dalga42-dosyalar _dalga42-belgeler _dalga42-pano _dalga42-surukle _dalga42-bildirim _dalga42-erisim: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh $(subst _dalga42-,,$@)

.PHONY: dalga42-ssh _dalga42-ssh
dalga42-ssh:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-ssh

_dalga42-ssh: $(X86_KAHIN_ON) $(RT)
	@mkdir -p build/dalga42 build/dalga37
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_openssh_qemu.py build/$$d --genis --ornek build/dalga42/ssh-$$d.ppm || exit $$?; \
	done

.PHONY: dalga42-guncel-bildirim _dalga42-guncel-bildirim
dalga42-guncel-bildirim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-guncel-bildirim

_dalga42-guncel-bildirim: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/disk/dalga41_guncel_qemu.py "build/$$d" --bildirim || exit $$?; \
	done

.PHONY: dalga42-saglamlik _dalga42-saglamlik
dalga42-saglamlik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-saglamlik

_dalga42-saglamlik: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh saglamlik

.PHONY: dalga42-imaj _dalga42-imaj
DALGA42_IMAJ ?= build/dalga42/masaustu-uefi.img
DALGA42_DERLEYICI ?= build/kemgu$(EXE)
dalga42-imaj:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-imaj

_dalga42-imaj: $(X86_KAHIN_ON)
	@mkdir -p build/dalga42/imaj
	@UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI=build/dalga42/imaj UEFI_DERLEYICI="$(DALGA42_DERLEYICI)" \
	  UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
	@for arac in masaustu ssh indir; do \
	  python3 -B tests/qemu/surec_elf.py "build/dalga42/imaj/$$arac.elf" \
	    --kaynak "test/kullanici/$$arac.kem" --derleyici "$(DALGA42_DERLEYICI)" || exit $$?; \
	done
	@python3 -B tests/qemu/uefi_imaj.py "$(DALGA42_IMAJ)" build/dalga42/imaj/esp/EFI/BOOT/BOOTX64.EFI \
	  build/dalga42/imaj/k.elf --masaustu build/dalga42/imaj/masaustu.elf \
	  --ssh build/dalga42/imaj/ssh.elf --indir build/dalga42/imaj/indir.elf

.PHONY: dalga42-arm _dalga42-arm
dalga42-arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-arm

_dalga42-arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@mkdir -p build/dalga42
	@export PYTHONDONTWRITEBYTECODE=1; \
	  for d in kemgu$(EXE) codegen$(EXE); do \
	    w=$$(mktemp -d "build/dalga42/arm-$$d.XXXXXX") || exit $$?; \
	    python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga42_arm_kahin.py "$$w" "build/$$d" \
	      --ornek "build/dalga42/arm-$$d.ppm" || exit $$?; \
	  done

.PHONY: dalga42-kilavuz _dalga42-kilavuz
dalga42-kilavuz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-kilavuz

_dalga42-kilavuz: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh kilavuz

.PHONY: dalga42-dose _dalga42-dose
dalga42-dose:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-dose

_dalga42-dose: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh dose

.PHONY: dalga42-takvim _dalga42-takvim
dalga42-takvim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-takvim

_dalga42-takvim: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh takvim

.PHONY: dalga42-uygulamalar _dalga42-uygulamalar
dalga42-uygulamalar:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-uygulamalar

_dalga42-uygulamalar: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh uygulamalar

.PHONY: dalga42-ekran-goruntusu _dalga42-ekran-goruntusu
dalga42-ekran-goruntusu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga42-ekran-goruntusu

_dalga42-ekran-goruntusu: $(X86_KAHIN_ON)
	@bash tests/drivers/ekran/dalga42_masaustu_harness.sh ekran-goruntusu

# Uzun sağlamlık ölçümü ve ARM64 kapısı ayrı hedeflerdir.
DALGA42_X86_KAPILARI := odak islemler cizim acilis cubuk menu duvar dosyalar belgeler \
	pano surukle bildirim erisim kilavuz dose takvim uygulamalar ekran-goruntusu

.PHONY: dalga42-kapilari
test-drivers: dalga42-kapilari

dalga42-kapilari:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(addprefix _dalga42-,$(DALGA42_X86_KAPILARI)); \
	else \
	  echo 'ATLANDI (QEMU veya OVMF yok): Dalga 42 masaüstü kapıları'; \
	fi
