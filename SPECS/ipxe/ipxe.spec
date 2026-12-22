# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
# SPDX-FileContributor: zhangjinqiang <jinqiang.oerv@isrc.iscas.ac.cn>
#
# SPDX-License-Identifier: MulanPSL-2.0

# The ROM build rules are maintained in the QEMU source tree.
%global qemu_version 11.1.2

Name:           ipxe
Version:        2.0.0
Release:        %autorelease
Summary:        Network boot ROMs for QEMU
License:        GPL-2.0-only AND GPL-2.0-or-later AND (GPL-2.0-or-later WITH UBDL-exception) AND BSD-2-Clause AND BSD-2-Clause-Patent AND BSD-3-Clause
URL:            https://ipxe.org/
VCS:            git:https://github.com/ipxe/ipxe.git
#!RemoteAsset:  sha256:9ed6d029be901a0ccc87cb2e5f9c774620f30f84ebdd507c6dd3e1e6229b7bd5
Source0:        https://github.com/ipxe/ipxe/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
#!RemoteAsset:  sha256:731b5681e4bb18be313231579b8efd0296c5b015fa36dc533874b639ba838016
Source1:        https://download.qemu.org/qemu-%{qemu_version}.tar.xz
# The ROMs are built with the native x86_64 compiler.
ExclusiveArch:  x86_64
BuildSystem:    autotools

BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(FindBin)
BuildRequires:  perl(Getopt::Long)
BuildRequires:  perl(lib)
BuildRequires:  pkgconfig(liblzma)

%description
iPXE is an open source network boot firmware. It supports booting over HTTP,
iSCSI, AoE and TFTP. This package provides the iPXE option ROMs for the network
cards emulated by QEMU, for both legacy BIOS and UEFI virtual machines.

%prep -a
# Use the ROM build rules of the matching QEMU release.
tar -xf %{SOURCE1} 'qemu-%{qemu_version}/roms/Makefile'
ln -s ../.. qemu-%{qemu_version}/roms/ipxe
mkdir qemu-%{qemu_version}/pc-bios

# No configure script.
%conf

%build
# QEMU combines the BIOS image and the UEFI driver with EfiRom from EDK2
# BaseTools. Accept its options and use the iPXE tools instead.
cat > efirom <<'EOF'
#!/bin/sh
set -e
while [ $# -gt 1 ]; do
    case $1 in
        -f) vendor=$2 ;;
        -i) device=$2 ;;
        -b) bios=$2 ;;
        -ec) driver=$2 ;;
        -o) output=$2 ;;
    esac
    shift 2
done
"$IPXE_SRC/util/efirom" -c -v "$vendor" -d "$device" "$driver" "$output.efirom"
perl "$IPXE_SRC/util/catrom.pl" "$bios" "$output.efirom" > "$output"
rm "$output.efirom"
EOF
chmod +x efirom
export IPXE_SRC=$PWD/src
%make_build -C src util/efirom
# The QEMU rules place the ROMs in the pc-bios directory of QEMU. An empty
# cross prefix stops the rules from searching PATH for a cross compiler.
# GCC 16 warns about ignored regparm attributes in the 64-bit build.
%make_build -C qemu-%{qemu_version}/roms -o edk2-basetools \
    V=1 NO_WERROR=1 x86_64_cross_prefix= EDK2_EFIROM=$PWD/efirom \
    pxerom efirom

%install
install -d %{buildroot}%{_datadir}/ipxe/qemu
install -p -m 0644 qemu-%{qemu_version}/pc-bios/*.rom %{buildroot}%{_datadir}/ipxe/qemu/

%check
# The upstream tests need a booted iPXE image. Check the ROM structure instead.
for rom in qemu-%{qemu_version}/pc-bios/efi-*.rom; do
    perl src/util/disrom.pl $rom > disrom.log
    grep -E 'Code type: +0x00' disrom.log
    grep -E 'EFI Machine type: +0x8664' disrom.log
    # QEMU rounds the ROM size up to 256 KiB. A larger ROM breaks migration.
    test $(stat -c %%s $rom) -le 262144
done

%files
%license COPYING COPYING.GPLv2 COPYING.UBDL
%doc README.md CHANGELOG.md
%dir %{_datadir}/ipxe
%dir %{_datadir}/ipxe/qemu
%{_datadir}/ipxe/qemu/efi-e1000.rom
%{_datadir}/ipxe/qemu/efi-e1000e.rom
%{_datadir}/ipxe/qemu/efi-eepro100.rom
%{_datadir}/ipxe/qemu/efi-ne2k_pci.rom
%{_datadir}/ipxe/qemu/efi-pcnet.rom
%{_datadir}/ipxe/qemu/efi-rtl8139.rom
%{_datadir}/ipxe/qemu/efi-virtio.rom
%{_datadir}/ipxe/qemu/efi-vmxnet3.rom
%{_datadir}/ipxe/qemu/pxe-e1000.rom
%{_datadir}/ipxe/qemu/pxe-e1000e.rom
%{_datadir}/ipxe/qemu/pxe-eepro100.rom
%{_datadir}/ipxe/qemu/pxe-ne2k_pci.rom
%{_datadir}/ipxe/qemu/pxe-pcnet.rom
%{_datadir}/ipxe/qemu/pxe-rtl8139.rom
%{_datadir}/ipxe/qemu/pxe-virtio.rom
%{_datadir}/ipxe/qemu/pxe-vmxnet3.rom

%changelog
%autochangelog
