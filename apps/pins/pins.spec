%global         app_id        io.github.fabrialberio.pinapp
%global         upstream_name pinapp
%global         forgeurl      https://github.com/fabrialberio/Pins
%global         tag           v%{version}

Name:           pins
Version:        2.4.9
Release:        1%{?dist}
Summary:        Create and edit app shortcuts
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.4
BuildRequires:  pkgconfig(glib-2.0)

Requires:       hicolor-icon-theme

%description
Pins allows you to customize your app menu by editing .desktop files.

Some of the things you can do are:
- changing an app icon that doesn't fit in with your theme,
- creating custom shortcuts to websites,
- hiding apps you don't want to see,
- editing properties in .desktop files.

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
%{_bindir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sun Nov 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 2.4.9-1
- What's new:
- @uwe-ss updated the German translation.
