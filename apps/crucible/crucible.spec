%if 0%{?eln}
%global         debug_package %{nil}
%endif
%global         app_ns        io.github.sugarycandybar
%global         app_id        %{app_ns}.Crucible
%global         forgeurl      https://github.com/sugarycandybar/Crucible
%global         tag           %{version}
%global         base_license  GPL-3.0-or-later AND CC0-1.0
%global         commit        398a3763d60f1efdef790d229a3be3f3f61f1028

Name:           crucible
Version:        1.3.1
Release:        1%{?dist}
Summary:        View specs and stress test hardware
License:        Apache-2.0 AND BSD-3-Clause AND CC0-1.0 AND GPL-3.0-or-later AND ISC AND MIT AND (MIT OR Unlicense)
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0) >= 0.22
BuildRequires:  pkgconfig(gtk4) >= 4.22
BuildRequires:  pkgconfig(libadwaita-1) >= 1.9.0

Requires:       hicolor-icon-theme
Requires:       stress-ng

%description
Crucible gives you a clear overview of your system hardware and lets you push it to its limits with built-in stress testing.
- View CPU, GPU, and memory details at a glance
- Run CPU or GPU stress tests
- Copy a spec sheet to share with others
- Monitor temperature and usage in real time
- Automatic safety cutoff when temperatures get too high

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build
cargo tree -e no-build,no-dev,no-proc-macro --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install
rm -f %{_scalableiconsdir}/%{app_id}.Devel.svg

%check
%meson_test

%files
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_ns}.{Hosty,Carabiner,Crucible}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.Stability.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Tue Dec 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.3.1-1
- Fixed NVIDIA GPU detection for temperature, usage and VRAM, and updated stress-ng.
