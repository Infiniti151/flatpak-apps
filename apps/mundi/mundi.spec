%if 0%{?eln}
%global _empty_manifest_terminate_build 0
%endif
%global         app_id          io.github.nacho.mundi
%global         forgeurl        https://github.com/nacho/mundi
%global         tag             v%{version}

Name:           mundi
Version:        1.4.0
Release:        1%{?dist}
Summary:        Learn geography
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  cargo
BuildRequires:  pkgconfig
BuildRequires:  gettext
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5

Requires:       hicolor-icon-theme

%description
Mundi is a geography learning application for the GNOME desktop. Explore interactive maps in discovery mode to learn regions, countries and continents, then test your knowledge with timed quizzes.

Features include discovery mode for free exploration, timed quizzes with score tracking, multiple exercises per country, and a results view to review your performance.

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

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/*.desktop
%{_gschemasdir}/*.gschema.xml
%{_scalableiconsdir}/*.svg
%{_metainfodir}/*.xml

%changelog
* Mon Dec 14 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.4.0-1
- New country: Brazil, with exercises for the states and the state capitals
- The list of countries is now sorted by name, with World first
- Complete translations for the new Brazil exercises

* Fri Nov 20 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.3.0-1
- New Italy exercises: rivers, lakes, mountain ranges, peaks and volcanoes, seas, islands and archipelagos, plains and hills, gulfs and peninsulas
- New Spain exercises: lakes, mountain ranges, peaks and volcanoes, seas, islands and archipelagos, plains and hills, gulfs and peninsulas
- New Galicia exercise: islands
- Hold to show the regions on the river maps

* Sat Nov 14 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.2.0-1
- New exercise: capitals of the regions of Italy
- Complete Galician, Japanese, Polish, Spanish and Turkish translations

* Thu Oct 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.0-1
- Softer colors for correct and wrong answers on the map
- Fix the zoomed map drawing over the quiz prompt
- Require GTK 4.16 or newer

* Fri Oct 23 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.1-1
- Fix the application icon failing to render in some environments
- Fix layout warnings on the exercise screen at small window sizes

* Sat Sep 12 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.15.0-1
- Add Japanese translation
- Migrate SVG parsing to quick-xml 0.42
- Updated dependencies

* Tue Aug 25 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.14.0-1
- Update to v0.14.0

* Wed Aug 12 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.13.0-1
- Update to v0.13.0

* Tue Jun 30 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.12.0-1
- Update to v0.12.0

* Thu Jun 04 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.11.0-1
- Update to v0.11.0

* Fri May 22 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.10.0-1
- Update to v0.10.0

* Sun May 17 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.9.0-1
- Update to v0.9.0

