
.PHONY: calistir_dalga29_ipv6 _calistir_dalga29_ipv6
calistir_dalga29_ipv6:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_ipv6

_calistir_dalga29_ipv6: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ipv6_test.kem tests/drivers/ag/ipv6_metin_test.kem tests/drivers/ag/slaac_test.kem tests/drivers/ag/tasima6_test.kem tests/drivers/ag/http_test.kem
	@bash tests/drivers/dalga29_ipv6.sh

.PHONY: calistir_dalga29_arac _calistir_dalga29_arac
calistir_dalga29_arac:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_arac

_calistir_dalga29_arac: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga29_arac.sh

.PHONY: calistir_dalga29_kes_cevir _calistir_dalga29_kes_cevir
calistir_dalga29_kes_cevir:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_kes_cevir

_calistir_dalga29_kes_cevir: $(X86_KAHIN_ON)
	@DALGA29_ARAC=kes bash tests/drivers/dalga29_arac.sh

.PHONY: calistir_dalga29_fark_ara _calistir_dalga29_fark_ara
calistir_dalga29_fark_ara:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_fark_ara

_calistir_dalga29_fark_ara: $(X86_KAHIN_ON)
	@DALGA29_ARAC=fark bash tests/drivers/dalga29_arac.sh

.PHONY: calistir_dalga29_ses _calistir_dalga29_ses
calistir_dalga29_ses:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_ses

_calistir_dalga29_ses: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/ac97_test.kem
	@bash tests/drivers/dalga29_x86.sh ses

.PHONY: calistir_dalga29_wav_cal _calistir_dalga29_wav_cal
calistir_dalga29_wav_cal:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_wav_cal

_calistir_dalga29_wav_cal: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/wav_test.kem
	@bash tests/drivers/dalga29_x86.sh wav_cal

.PHONY: calistir_dalga29_ciz _calistir_dalga29_ciz
calistir_dalga29_ciz:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_ciz

_calistir_dalga29_ciz: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/cizim_test.kem
	@bash tests/drivers/dalga29_x86.sh ciz

.PHONY: calistir_dalga29_bmp _calistir_dalga29_bmp
calistir_dalga29_bmp:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_bmp

_calistir_dalga29_bmp: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/bmp_test.kem
	@bash tests/drivers/dalga29_x86.sh bmp

.PHONY: calistir_dalga29_ext4 _calistir_dalga29_ext4
calistir_dalga29_ext4:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_ext4

_calistir_dalga29_ext4: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/fs/ext4_extent_test.kem tests/drivers/fs/ext2_buyuk_test.kem
	@bash tests/drivers/dalga29_x86.sh ext4

.PHONY: calistir_dalga29_alan _calistir_dalga29_alan
calistir_dalga29_alan:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_alan

_calistir_dalga29_alan: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga29_x86.sh alan

.PHONY: calistir_dalga29_grup _calistir_dalga29_grup
calistir_dalga29_grup:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_grup

_calistir_dalga29_grup: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/kabuk_ikame_test.kem
	@bash tests/drivers/dalga29_x86.sh grup

.PHONY: calistir_dalga29_durum _calistir_dalga29_durum
calistir_dalga29_durum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_durum

_calistir_dalga29_durum: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/uygulama/durum_test.kem
	@bash tests/drivers/dalga29_x86.sh durum

.PHONY: calistir_dalga29_arm_dosya _calistir_dalga29_arm_dosya
calistir_dalga29_arm_dosya:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_arm_dosya

_calistir_dalga29_arm_dosya: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga29_arm_dosya_kahin.py

.PHONY: calistir_dalga29_arm_ag _calistir_dalga29_arm_ag
calistir_dalga29_arm_ag:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_arm_ag

_calistir_dalga29_arm_ag: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga29_arm_ag_kahin.py

# Dalga 29 kapıları aynı make çağrısında ortak derleme önkoşullarını paylaşır.
.PHONY: test_dalga29 _test_dalga29 calistir_dalga29_kilavuz
test_dalga29:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _test_dalga29

_test_dalga29: _calistir_dalga29_ipv6 _calistir_dalga29_arac _calistir_dalga29_kes_cevir \
	_calistir_dalga29_fark_ara _calistir_dalga29_ses _calistir_dalga29_wav_cal _calistir_dalga29_ciz \
	_calistir_dalga29_bmp _calistir_dalga29_ext4 _calistir_dalga29_alan _calistir_dalga29_grup \
	_calistir_dalga29_durum _calistir_dalga29_arm_dosya _calistir_dalga29_arm_ag calistir_dalga29_kilavuz

calistir_dalga29_kilavuz:
	@python3 tools/codex/dalga27_kilavuz.py

.PHONY: calistir_dalga29_dns6 _calistir_dalga29_dns6
calistir_dalga29_dns6:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_dns6

_calistir_dalga29_dns6: $(X86_KAHIN_ON)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/udp_dns_test.kem
	@bash tests/drivers/dalga29_x86.sh dns6

_test_dalga29: _calistir_dalga29_dns6

.PHONY: calistir_dalga29_fare _calistir_dalga29_fare
calistir_dalga29_fare:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_fare

_calistir_dalga29_fare: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga29_x86.sh fare

_test_dalga29: _calistir_dalga29_fare

.PHONY: calistir_dalga29_htree _calistir_dalga29_htree
calistir_dalga29_htree:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_htree

_calistir_dalga29_htree: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga29_x86.sh htree

_test_dalga29: _calistir_dalga29_htree

.PHONY: calistir_dalga29_fark_r _calistir_dalga29_fark_r
calistir_dalga29_fark_r:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga29_fark_r

_calistir_dalga29_fark_r: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga29_x86.sh fark_r

_test_dalga29: _calistir_dalga29_fark_r
