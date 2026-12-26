%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              dev.zelikos.rollit
%global         forgeurl            https://codeberg.org/zelikos/chance
%global         tag                 %{version}
%global         upstream_name       rollit

Name:           chance
Version:        4.0.4
Release:        1%{?dist}
Summary:        Roll the dice
License:        GPL-3.0-or-later AND MIT AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.18.0
BuildRequires:  pkgconfig(libadwaita-1) >= 1.7

Requires:       hicolor-icon-theme

%description
Roll six-sided dice by default, or roll custom dice of up to 999 sides. Save frequently-used dice to the tray. Copy roll results to the clipboard from the history pane. Results are remembered until the app is closed or they are manually cleared.

Keyboard shortcuts:
- Roll the dice with Ctrl+R
- Select dice with Ctrl+,
- Copy the last result with Ctrl+C
- Toggle the roll history pane with F9
- Clear roll history with Ctrl+L
- Undo the clear with Ctrl+Z

%prep
%forgeautosetup -p1

# Fix appstreamcli option typo
sed -i 's/--nonet/--no-net/g' data/meson.build

%conf
%meson

%build
%meson_build
env CARGO_HOME=%{_vpath_builddir}/cargo-home cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install

%find_lang %{upstream_name}

%check
%meson_test
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
glib-compile-schemas --dry-run --strict %{buildroot}%{_gschemasdir}/

%files -f %{upstream_name}.lang
%license COPYING LICENSE.dependencies
%doc README.md
%{_bindir}/%{upstream_name}
%{_datadir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.0.4-1
- This release updates Chance to the GNOME 51 runtime, and also marks development completely moving off of GitHub over here to Codeberg.
