%global         app_id        io.github.philippkosarev.bmi
%global         forgeurl      https://github.com/philippkosarev/bmi
%global         tag           v%{version}

Name:           bmi
Version:        5.0
Release:        1%{?dist}
Summary:        Calculate body health metrics
License:        GPL-2.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject

%description
Calculator for body health metrics. Built with GTK4 and LibAdwaita.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}
%py3_shebang_fix %{buildroot}%{_bindir}/%{name} %{buildroot}%{_datadir}/%{name}/

%check
%meson_test

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Nov 28 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v5.0-1
- Version 5.0
- Removed advanced mode
- Added ability to input fractional values
- Show more decimal places for results
- Minor user interface layout and styling changes
- Improved performance
- Updated GNOME Flatpak Runtime to version 51
- Added French translations (by pcharlanes)
- Added Vietnamese translations (by Huỳnh Thiện Lộc)
- Added German translations (by Vincon)
- ... (see upstream for full release notes)
