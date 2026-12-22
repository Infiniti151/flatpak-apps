%global         app_id        org.tabos.twofun
%global         forgeurl      https://gitlab.com/tabos/twofun
%global         tag           %{version}

Name:           twofun
Version:        0.5.1
Release:        1%{?dist}
Summary:        Touch based reaction game for two players
License:        GPL-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.40.0
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(gio-2.0) >= 2.50
BuildRequires:  pkgconfig(gtk4) >= 4.0
BuildRequires:  pkgconfig(libadwaita-1) >= 1.0.0

Requires:       hicolor-icon-theme

%description
Multiplayer game collection for touch devices, like "Hit when white", "3 of a kind", "Color matching", and more

%prep
%forgeautosetup -p1

# Relax AppStream validation
sed -i -E "s/(args:[[:space:]]*\[)'validate'(,[[:space:]]*appstream_file\])/\1'validate-relax', '--nonet'\2/" data/meson.build

%conf
%meson

%build
%meson_build

%install
%meson_install

%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Tue Dec 22 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.5.1-1
- Update to 0.5.1
