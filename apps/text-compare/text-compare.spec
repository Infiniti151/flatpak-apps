%global         app_id         io.github.josephmawa.TextCompare
%global         upstream_name  TextCompare
%global         forgeurl       https://github.com/josephmawa/TextCompare
%global         tag            v%{version}

Name:           text-compare
Version:        0.1.12
Release:        1%{?dist}
Summary:        Text snippet comparison
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  gjs
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)

Requires:       gjs
Requires:       gtk4
Requires:       libadwaita
Requires:       hicolor-icon-theme

%description
Compare old and new text.

Below are the main features of Text Compare:
- Compare two versions of the same text
- Switch to dark, light, or system mode
- Compare text in real time

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{upstream_name}

%check
%meson_test

%files -f %{upstream_name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{app_id}
%{_datadir}/%{upstream_name}/
%{_appsdir}/*.desktop
%{_scalableiconsdir}/*.svg
%{_symboliciconsdir}/*.svg
%{_gschemasdir}/*.gschema.xml
%{_metainfodir}/*.xml
%{_dbusservicesdir}/*.service

%changelog
* Sun Oct 18 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.1.12-1
- Upgrade to Gnome runtime version 51

* Fri May 08 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.1.11-1
- Update to v0.1.11
