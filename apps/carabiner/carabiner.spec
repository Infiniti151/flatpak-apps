%if 0%{?eln}
%global         debug_package %{nil}
%endif
%global         app_ns        io.github.sugarycandybar
%global         app_id        %{app_ns}.Carabiner
%global         forgeurl      https://github.com/sugarycandybar/Carabiner
%global         commit        fec5f1e748e1107b4aade1d5e2b3c306b86888f7

Name:           carabiner
Version:        1.0.4
Release:        1%{?dist}
Summary:        Create and manage network tunnels
License:        GPL-3.0-or-later AND CC0-1.0 AND MIT AND Apache-2.0 AND ISC AND BSD-3-Clause AND CDLA-Permissive-2.0 AND Unicode-3.0 AND Zlib AND (0BSD OR MIT OR Apache-2.0) AND (Apache-2.0 OR BSL-1.0) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND (Unlicense OR MIT)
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
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  gcc
BuildRequires:  pkgconfig(gtk4) >= 4.22
BuildRequires:  pkgconfig(libadwaita-1) >= 1.9
BuildRequires:  pkgconfig(glib-2.0)

Requires:       hicolor-icon-theme

%description
Carabiner is an easy-to-use utility for HTTP, UDP, or TCP services. Share local web servers, game servers, or other network services.
- Ngrok, Playit, and Cloudflare tunnels.
- Simple setup wizards for creating new tunnels
- Live monitoring of tunnel status and details
- Background service support for persistent tunnels

%prep
%forgeautosetup -p1

sed -i "s/get_option('buildtype') == 'release'/get_option('buildtype') == 'plain'/" src/meson.build

%conf
%meson

%build
%meson_build
cargo tree -e no-build,no-dev,no-proc-macro --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install

%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license COPYING LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_ns}.{Hosty,Carabiner,Crucible}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Dec 28 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.4-1
- Improved playit tunnel integration
