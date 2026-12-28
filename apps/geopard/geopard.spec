%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              com.ranfdev.Geopard
%global         forgeurl            https://github.com/ranfdev/Geopard
%global         tag                 v%{version}

Name:           geopard
Version:        1.7.0
Release:        1%{?dist}
Summary:        Browse Gemini pages
License:        GPL-3.0-or-later AND MIT AND Unicode-DFS-2016
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  clippy
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(gio-2.0) >= 2.66
BuildRequires:  pkgconfig(glib-2.0) >= 2.66
BuildRequires:  pkgconfig(gtk4) >= 4.0.0
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5

Requires:       hicolor-icon-theme

%description
Geopard is a browser for the Gemini protocol, that is, a lighter alternative to the web. Use Geopard to browse the space and reach hundreds of Gemini capsules! Read stories, download files, play games...

Features:
- Colors! The browser will have a different color for each domain you visit.
- Fast (async core + caching): Streams content by default. That means you can open pages even when you have connection speeds of Kb/s. It also caches pages in the history, so you can go back/forward in an instant
- Can download binary files: The download will start as soon as you open the corresponding link. You can always cancel it by opening another page.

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
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sun Nov 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.7.0-1
- Updated GNOME SDK to 48
- Fixed regression with updated libadwaita, causing a narrow text view
- Many translations added
- Window size is now saved on close
