%global         app_id        org.tabos.bloodpressure
%global         forgeurl      https://gitlab.com/tabos/blood-pressure
%global         tag           %{version}

Name:           blood-pressure
Version:        1.1.0
Release:        1%{?dist}
Summary:        Record and analyse your blood pressure
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.62.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.10
BuildRequires:  pkgconfig(libadwaita-1) >= 1.4

Requires:       hicolor-icon-theme

%description
Blood Pressure lets you log systolic and diastolic blood pressure and pulse, view trends in charts, and analyse statistics according to ESH/ESC guidelines.

Blutdruck ermöglicht die Erfassung von systolischem und diastolischem Blutdruck sowie Puls, zeigt den Verlauf in Diagrammen und bietet eine statistische Analyse nach ESH/ESC-Leitlinien.
- Log measurements with date, time, and optional note
- History charts with configurable time range
- Statistics: mean, min/max, trends, classification
- Import and export CSV
- Print logs and charts
- Adaptive layout for desktop and mobile (Phosh)

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}

%check
%meson_test
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
glib-compile-schemas --dry-run --strict %{buildroot}%{_gschemasdir}/

%files -f %{name}.lang
%license COPYING
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Dec 21 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.0-1
- # Changelog
- ## [Unreleased]
- ### Features
- Add edit measurement option (Jan-Michael Brummer)
- Add Polish translation (Łukasz Horodecki)
- ### Bug Fixes
- Fix compiler warning (Jan-Michael Brummer)
- ### Other Changes
- Icon: Fix application red border (Jan-Michael Brummer)
- Print: Increase spacing between diastolic and pulse (Jan-Michael Brummer)
- ... (see upstream for full release notes)
