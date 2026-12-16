%global         app_id        app.drey.MultiplicationPuzzle
%global         forgeurl      https://gitlab.gnome.org/mterry/gmult
%global         tag           %{version}
%global         upstream_name gmult

Name:           multiplication-puzzle
Version:        0
Release:        1%{?dist}
Summary:        Solve a math mystery
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  valac
BuildRequires:  pkgconfig(glib-2.0) >= 2.76
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8

Requires:       hicolor-icon-theme

%description
Multiplication Puzzle is a simple game inspired by the multiplication game inside the popular editor emacs.

You are presented with a long multiplication problem where a 3-digit number is multiplied by a 2-digit number, yielding two intermediate 4-digit numbers and a final 5-digit answer. However, all the digits are replaced by letters.

Your job is to discover which letters are which digits.

%prep
%forgesetup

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
%license LICENSE.md
%doc NEWS.md README.md
%{_bindir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/{%{app_id}.svg,%{app_id}-symbolic.svg}
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml
