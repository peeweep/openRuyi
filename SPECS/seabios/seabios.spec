# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
# SPDX-FileContributor: zhangjinqiang <jinqiang.oerv@isrc.iscas.ac.cn>
#
# SPDX-License-Identifier: MulanPSL-2.0

# The ROM build configurations are maintained in the QEMU source tree.
%global qemu_version 11.1.2

Name:           seabios
Version:        1.17.0
Release:        %autorelease
Summary:        Open source implementation of a 16-bit x86 BIOS
License:        LGPL-3.0-only
URL:            https://www.seabios.org/
VCS:            git:https://review.coreboot.org/seabios.git
#!RemoteAsset:  sha256:5159a35fac5c1579dd5d702001033c826ce45d30d3bd657ec1b2695455997712
Source0:        https://www.seabios.org/downloads/seabios-%{version}.tar.gz
#!RemoteAsset:  sha256:731b5681e4bb18be313231579b8efd0296c5b015fa36dc533874b639ba838016
Source1:        https://download.qemu.org/qemu-%{qemu_version}.tar.xz
ExclusiveArch:  x86_64
BuildSystem:    autotools

BuildRequires:  make
BuildRequires:  python3

%description
SeaBIOS is an open source implementation of a 16-bit x86 BIOS. It provides the
standard BIOS calling interfaces and is the default BIOS for QEMU x86 virtual
machines.

%package        vga
Summary:        Open source VGA BIOS implementation for QEMU
Provides:       seavgabios = %{version}-%{release}

%description    vga
SeaVGABIOS is an open source VGA BIOS implementation. This package provides
the VGA option ROMs for the display devices emulated by QEMU.

%prep -a
# Only the ROM build configurations are needed from the QEMU sources.
tar -xf %{SOURCE1} --strip-components=2 --wildcards \
    'qemu-%{qemu_version}/roms/config.*'

# No configure script.
%conf

%build
# build_rom <configuration> <ROM name in the build directory> <QEMU ROM name>
# A non-empty EXTRAVERSION keeps the build time and host name out of the ROMs.
build_rom() {
    local out=$PWD/builds/$1/
    mkdir -p "$out" roms
    cp "config.$1" "$out/.config"
    for target in oldnoconfig all; do
        %make_build V=1 PYTHON=python3 EXTRAVERSION=-%{release} \
            KCONFIG_CONFIG="$out/.config" OUT="$out" $target
    done
    cp "$out/$2" "roms/$3"
}

build_rom seabios-128k bios.bin bios.bin
build_rom seabios-256k bios.bin bios-256k.bin
build_rom seabios-microvm bios.bin bios-microvm.bin
build_rom vga-isavga vgabios.bin vgabios.bin
for card in ati bochs-display cirrus qxl ramfb stdvga virtio vmware; do
    build_rom vga-$card vgabios.bin vgabios-$card.bin
done

%install
install -d %{buildroot}%{_datadir}/seabios %{buildroot}%{_datadir}/seavgabios
install -p -m 0644 roms/bios*.bin %{buildroot}%{_datadir}/seabios/
install -p -m 0644 roms/vgabios*.bin %{buildroot}%{_datadir}/seavgabios/

%check
# Upstream has no test suite. QEMU relies on these exact BIOS image sizes.
test $(stat -c %%s roms/bios.bin) -eq 131072
test $(stat -c %%s roms/bios-256k.bin) -eq 262144
test $(stat -c %%s roms/bios-microvm.bin) -eq 131072

%files
%license COPYING COPYING.LESSER
%doc README
%dir %{_datadir}/seabios
%{_datadir}/seabios/bios.bin
%{_datadir}/seabios/bios-256k.bin
%{_datadir}/seabios/bios-microvm.bin

%files vga
%license COPYING COPYING.LESSER
%dir %{_datadir}/seavgabios
%{_datadir}/seavgabios/vgabios.bin
%{_datadir}/seavgabios/vgabios-ati.bin
%{_datadir}/seavgabios/vgabios-bochs-display.bin
%{_datadir}/seavgabios/vgabios-cirrus.bin
%{_datadir}/seavgabios/vgabios-qxl.bin
%{_datadir}/seavgabios/vgabios-ramfb.bin
%{_datadir}/seavgabios/vgabios-stdvga.bin
%{_datadir}/seavgabios/vgabios-virtio.bin
%{_datadir}/seavgabios/vgabios-vmware.bin

%changelog
%autochangelog
