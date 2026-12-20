# KEMGU sürücü testleri — kök Makefile'a DOKUNMADAN ayrı harness (AGENTS.md:72).
#
# Kullanım (repo kökünden):
#   make -f tests/drivers/Makefile.drivers                       # tüm yeşil sürücü testleri
#   make -f tests/drivers/Makefile.drivers calistir_blk_oku_test
#   make -f tests/drivers/Makefile.drivers calistir_tcp_kayip_pcap # x86 QEMU, C ve self-host
#
# Önkoşul kemgu + runtime: kök Makefile target'ları ile derlenir (kök Makefile
# DEĞİŞTİRİLMEZ, yalnız çağrılır). Recipe: `kullan` import'ları kemgu tarafından
# CWD-göreli (repo kökü) çözülür; --llvm | clang -x ir | çalıştır, exit 0 = geçti.

ifeq ($(OS),Windows_NT)
EXE := .exe
else
EXE :=
endif

KEMGU  := build/kemgu$(EXE)
RT     := build/kdl_runtime.o build/kdl_runtime_mmio.o
DTESTS := tests/drivers/virtio

.PHONY: drivers_test onkosul calistir_blk_oku_test calistir_mmio_mock_test calistir_duzenle_pano \
	calistir_tcp_kayip_pcap _calistir_tcp_kayip_pcap \
	calistir_tcp_coklu _calistir_tcp_coklu calistir_dhcp_kira _calistir_dhcp_kira \
	calistir_http_kalici _calistir_http_kalici calistir_usb_yuk _calistir_usb_yuk \
	calistir_disk_dolu _calistir_disk_dolu calistir_ps_qmp _calistir_ps_qmp \
	calistir_seri_qmp _calistir_seri_qmp calistir_fsck_qmp _calistir_fsck_qmp \
	calistir_rota_qmp _calistir_rota_qmp

drivers_test: calistir_mmio_mock_test calistir_blk_oku_test calistir_duzenle_pano
	@echo "=== Tum (yesil) surucu testleri gecti ==="

.PHONY: test-drivers lint
test-drivers: drivers_test
