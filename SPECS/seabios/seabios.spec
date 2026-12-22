# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
# SPDX-FileContributor: zhangjinqiang <jinqiang.oerv@isrc.iscas.ac.cn>
#
# SPDX-License-Identifier: MulanPSL-2.0

# The ROM build rules and configurations are maintained in the QEMU source tree.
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
# The ROMs are built with the native x86_64 compiler.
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
# Use the ROM build rules and configurations of the matching QEMU release.
tar -xf %{SOURCE1} --wildcards \
    'qemu-%{qemu_version}/roms/Makefile' 'qemu-%{qemu_version}/roms/config.*'
ln -s ../.. qemu-%{qemu_version}/roms/seabios
mkdir qemu-%{qemu_version}/pc-bios

# No configure script.
%conf

%build
# The QEMU rules place the ROMs in the pc-bios directory of QEMU. A non-empty
# EXTRAVERSION keeps the build time and host name out of the ROMs. An empty
# cross prefix stops the rules from searching PATH for a cross compiler.
# Build one configuration at a time: parallel whole-program compilations of all
# configurations need more memory than small build machines have.
%make_build -C qemu-%{qemu_version}/roms --eval=.NOTPARALLEL: V=1 \
    PYTHON=python3 FIRMWARE_EXTRAVERSION=-%{release} x86_64_cross_prefix= \
    bios vgabios

%install
install -d %{buildroot}%{_datadir}/seabios %{buildroot}%{_datadir}/seavgabios
install -p -m 0644 qemu-%{qemu_version}/pc-bios/bios*.bin %{buildroot}%{_datadir}/seabios/
install -p -m 0644 qemu-%{qemu_version}/pc-bios/vgabios*.bin %{buildroot}%{_datadir}/seavgabios/

%check
# Upstream has no test suite. QEMU relies on these exact BIOS image sizes.
cd qemu-%{qemu_version}/pc-bios
test $(stat -c %%s bios.bin) -eq 131072
test $(stat -c %%s bios-256k.bin) -eq 262144
test $(stat -c %%s bios-microvm.bin) -eq 131072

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
