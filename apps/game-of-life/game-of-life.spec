%if 0%{?eln}
%global         debug_package  %{nil}
%endif
%global         app_id         com.github.sixpounder.GameOfLife
%global         forgeurl       https://github.com/sixpounder/game-of-life
%global         tag            v%{version}

Name:           game-of-life
Version:        0.6.1
Release:        1%{?dist}
Summary:        Play Conway's Game of Life
License:        GPL-3.0-or-later AND MIT AND Unicode-DFS-2016
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(gtk4) >= 4.6.0
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(glib-2.0)

Requires:       hicolor-icon-theme

%description
Game of Life lets you simulate simple universes made of cells that can be alive or dead, and evolve according to simple rules.

Current features:
- Random seed universes
- Provide start templates
- Manually edit universes
- Save and restore snapshots

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build
env CARGO_HOME=%{_vpath_builddir}/cargo-home cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install
%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license COPYING LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_appdatadir}/%{app_id}.appdata.xml

%changelog
* Sun Dec 13 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.6.1-1
- This release updates Gnome runtime to version 49
