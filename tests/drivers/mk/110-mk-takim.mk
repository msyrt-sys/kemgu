# G75 · yalnız sürücü mk'lerinde tarifi olan, kısa ve ikizi olmayan deneyler tam takımda.
# Geniş takım elle başlatılıyor: 33e7236b ARM SSH'yi bozduğunda hiçbir koşum göstermedi (D-1122).
ifndef MKTAKIM_DAHIL
MKTAKIM_DAHIL := 1

MKT_KONAK := calistir_mmio_mock_test calistir_blk_oku_test calistir_duzenle_pano calistir_ext2_meta calistir_ext2_buyuk \
	calistir_dalga28_qmp_akisi calistir_dalga36_vt calistir_fsonarim330
MKT_SSH := calistir_dalga36_kripto calistir_dalga36_sha512 calistir_dalga36_rastgele calistir_dalga37_p256_vektor \
	calistir_dalga37_konak calistir_dalga37_terminal calistir_ssh56
MKT_KABUK := calistir_ext2_vfs calistir_dalga28_betik calistir_dalga29_ses calistir_tampon144
MKT_ARM := calistir_dalga35_arm_parite calistir_dalga37_ssh_arm

ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
MKT_SEMSIYE := calistir_surucu_konak calistir_x86_surucu_ssh calistir_x86_surucu_kabuk calistir_arm_surucu_ssh
.PHONY: $(MKT_SEMSIYE)
test_tumu: $(MKT_SEMSIYE) calistir_donusum
kapi_sinifi_diger: calistir_surucu_konak
kapi_sinifi_derleyici: calistir_donusum
kapi_sinifi_x86-qemu: calistir_x86_surucu_ssh calistir_x86_surucu_kabuk
kapi_sinifi_arm-qemu: calistir_arm_surucu_ssh
$(MKT_SEMSIYE): export KEMGU_ELF_ONBELLEK := 1

# Ortak nesneler kökte önkoşuldur: eşzamanlı alt make'ler aynı dosyayı yazmasın.
$(MKT_SEMSIYE): $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
calistir_x86_surucu_ssh: calistir_stdlib_check
calistir_arm_surucu_ssh: calistir_kem_os_arm

MKT_X86 := komut:qemu-system-x86_64 dosya:/usr/share/OVMF/OVMF_CODE_4M.fd
MKT_SSHD := dosya:/usr/sbin/sshd modul:paramiko modul:cryptography
# Yalnız 3 atlamadır; gerek denetiminin kendi hatası kapıyı düşürür.
MKT_GEREK = python3 -B -X utf8 tools/kapi/gerek.py $@
MKT_ATLA := || { rc=$$?; [ $$rc = 3 ] && exit 0; exit $$rc; }
calistir_surucu_konak:
	+@$(MKT_GEREK) komut:clang $(MKT_ATLA); \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(MKT_KONAK)
calistir_x86_surucu_ssh:
	+@$(MKT_GEREK) $(MKT_X86) $(MKT_SSHD) $(MKT_ATLA); \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(MKT_SSH)
calistir_x86_surucu_kabuk:
	+@$(MKT_GEREK) $(MKT_X86) komut:mke2fs komut:debugfs $(MKT_ATLA); \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $(MKT_KABUK)
calistir_arm_surucu_ssh:
	+@$(MKT_GEREK) komut:qemu-system-aarch64 komut:mke2fs komut:debugfs $(MKT_SSHD) $(MKT_ATLA); \
	  $(MAKE) -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 $(MKT_ARM)
endif
endif

include tests/drivers/mk/147-onbellek.mk
include tests/drivers/mk/152-surec.mk
include tests/drivers/mk/159-ilkgun.mk
include tests/drivers/mk/161-kanit.mk
include tests/drivers/mk/162-gercek.mk
include tests/drivers/mk/160-duzenleyici.mk
include tests/drivers/mk/158-sabotaj.mk
include tests/drivers/mk/156-kural.mk
include tests/drivers/mk/163-matris.mk
include tests/drivers/mk/164-yerlesim.mk
include tests/drivers/mk/166-yol.mk
include tests/drivers/mk/167-senaryo.mk
include tests/drivers/mk/168-lsp.mk
include tests/drivers/mk/169-kural.mk
include tests/drivers/mk/175-kopya.mk
include tests/drivers/mk/170-hiz.mk
include tests/drivers/mk/174-hiz.mk
include tests/drivers/mk/173-hizos.mk
include tests/drivers/mk/177-hiz.mk
include tests/drivers/mk/179-hiz.mk

include tests/drivers/mk/182-takim.mk
include tests/drivers/mk/184-akis.mk
include tests/drivers/mk/189-genis.mk
include tests/drivers/mk/208-takim.mk
include tests/drivers/mk/233-takim.mk
include tests/drivers/mk/243-takim.mk
include tests/drivers/mk/267-konak.mk
