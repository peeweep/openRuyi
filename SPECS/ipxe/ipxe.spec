# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
# SPDX-FileContributor: zhangjinqiang <jinqiang.oerv@isrc.iscas.ac.cn>
#
# SPDX-License-Identifier: MulanPSL-2.0

# Network cards emulated by QEMU, as <PCI vendor and device ID>:<QEMU ROM name>
%global qemu_roms 8086100e:e1000 808610d3:e1000e 80861209:eepro100 10ec8029:ne2k_pci 10222000:pcnet 10ec8139:rtl8139 1af41000:virtio 15ad07b0:vmxnet3

Name:           ipxe
Version:        2.0.0
Release:        %autorelease
Summary:        Network boot ROMs for QEMU
License:        GPL-2.0-only AND GPL-2.0-or-later AND (GPL-2.0-or-later WITH UBDL-exception) AND BSD-2-Clause AND BSD-2-Clause-Patent AND BSD-3-Clause
URL:            https://ipxe.org/
VCS:            git:https://github.com/ipxe/ipxe.git
#!RemoteAsset:  sha256:9ed6d029be901a0ccc87cb2e5f9c774620f30f84ebdd507c6dd3e1e6229b7bd5
Source0:        https://github.com/ipxe/ipxe/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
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

# No configure script.
%conf

%build
targets=
for rom in %{qemu_roms}; do
    id=${rom%%:*}
    targets="$targets bin/$id.rom bin-x86_64-efi/$id.efirom"
done
# GCC 16 warns about ignored regparm attributes in the 64-bit build.
%make_build -C src V=1 NO_WERROR=1 CONFIG=qemu $targets

# QEMU uses the efi-*.rom images for both firmware types, so they must contain
# the legacy BIOS image followed by the UEFI image.
mkdir roms
for rom in %{qemu_roms}; do
    id=${rom%%:*}
    name=${rom#*:}
    cp src/bin/$id.rom roms/pxe-$name.rom
    perl src/util/catrom.pl src/bin/$id.rom src/bin-x86_64-efi/$id.efirom \
        > roms/efi-$name.rom
done

%install
install -d %{buildroot}%{_datadir}/ipxe/qemu
install -p -m 0644 roms/*.rom %{buildroot}%{_datadir}/ipxe/qemu/

%check
# The upstream tests need a booted iPXE image. Check the ROM structure instead.
for rom in %{qemu_roms}; do
    name=${rom#*:}
    perl src/util/disrom.pl roms/efi-$name.rom > disrom.log
    grep -E 'Code type: +0x00' disrom.log
    grep -E 'EFI Machine type: +0x8664' disrom.log
    # QEMU rounds the ROM size up to 256 KiB. A larger ROM breaks migration.
    test $(stat -c %%s roms/efi-$name.rom) -le 262144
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
