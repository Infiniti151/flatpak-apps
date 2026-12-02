%global         app_id        it.mijorus.whisper
%global         forgeurl      https://github.com/mijorus/whisper
%global         tag           %{version}

Name:           whisper
Version:        1.3.1
Release:        1%{?dist}
Summary:        Listen to your mic
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  ninja-build
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glib2-devel
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  libappstream-glib
BuildRequires:  python3-devel

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject
Requires:       python3-pulsectl
Requires:       python3-dbus

%description
Whisper allows you to listen to your microphone through your speakers using Pipewire

%prep
%forgesetup

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}
%py3_shebang_fix %{buildroot}%{_bindir}/%{name} %{buildroot}%{_datadir}/%{name}/

# Remove meson.build
rm -f %{buildroot}%{_hicolordir}/scalable/actions/meson.build

# Remove stray input template
rm -f %{buildroot}%{_datadir}/%{name}/%{name}/%{name}.in

%check
%meson_test "Validate desktop file" "Validate schema file"

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_hicolordir}/scalable/actions/%{name}-*-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_datadir}/appdata/%{app_id}.appdata.xml

%changelog
* Sun Nov 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.3.1-1
- Updated output naming for complex audio cards
