%global         app_id        it.mijorus.collector
%global         forgeurl      https://github.com/mijorus/collector
%global         tag           %{version}

Name:           collector
Version:        1.0.3
Release:        1%{?dist}
Summary:        Drag and Drop to the next level
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/collector/rpm-private-icons.patch

BuildRequires:  meson >= 0.62.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject
Requires:       python3-pillow
Requires:       python3-requests

%description
Collector is a simple utility that allows you to drag multiple files into a single window and drop them anywhere! It can also download images automatically when pasting urls.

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

# Set execute bit
chmod 0755 %{buildroot}%{_bindir}/%{name}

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
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sun Nov 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.3-1
- - Updated to SDK 49 (Finally)
- - Small UI touches
