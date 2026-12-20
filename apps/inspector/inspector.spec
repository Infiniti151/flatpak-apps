%global         app_id        io.github.nokse22.inspector
%global         forgeurl      https://github.com/Nokse22/inspector
%global         commit        f20da8e0eb2038322c2d89578691a7ce6e705686

Name:           inspector
Version:        0.3.0
Release:        1%{?dist}
Summary:        View information about your system
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/inspector/rpm-inspector-label-text.patch

BuildRequires:  meson >= 0.62.0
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
Requires:       python3-markdown-it-py
Requires:       python3-weasyprint

%description
View information about: Usb devices, Disk, Memory, PCI devices, Network, CPU, Motherboard and bios, System and distro

%prep
%forgeautosetup -p1

# Relax AppStream validation
sed -i -E "s/(args:[[:space:]]*\[)'validate'(,[[:space:]]*appstream_file\])/\1'validate-relax', '--nonet'\2/" data/meson.build

%conf
%meson

%build
%meson_build

%install
%meson_install

# Ensure bindir launcher is executable (upstream configure_file install_mode lacks executable bits)
chmod 0755 %{buildroot}%{_bindir}/%{name}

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
%{_appdatadir}/%{app_id}.appdata.xml

%changelog
* Sun Dec 20 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.0-1
- Added German translation
- Added Russian translation
- Added French translation
- Added Norwegian Bokmål translation
- Added Chinese translation
