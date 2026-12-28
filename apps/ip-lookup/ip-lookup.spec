%global         app_id        io.github.bytezz.IPLookup
%global         forgeurl      https://github.com/Bytezz/IPLookup-gtk
%global         tag           v%{version}
%global         upstream_name iplookup

Name:           ip-lookup
Version:        0.5.0
Release:        1%{?dist}
Summary:        Find info about an IP address
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  libappstream-glib
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject

%description
Look up details such as the internet provider and geographic location for an IP address.

%prep
%forgeautosetup -p1
# Relax the appstream validation
sed -i -E "s/args:[[:space:]]*\['validate'/args: ['--nonet', 'validate-relax'/" data/meson.build

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{upstream_name}
%py3_shebang_fix %{buildroot}%{_bindir}/%{upstream_name} %{buildroot}%{_datadir}/%{upstream_name}/

%check
%meson_test

%files -f %{upstream_name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{upstream_name}
%{_datadir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_appdatadir}/%{app_id}.appdata.xml

%changelog
* Wed Dec 16 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.5.0-1
- LibAdapta support (set environment variable `LIBADAPTA=1`)
- Brazilian Portuguese translation
