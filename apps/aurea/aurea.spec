%global         app_id        io.github.cleomenezesjr.aurea
%global         forgeurl      https://github.com/CleoMenezesJr/Aurea
%global         tag           %{version}

Name:           aurea
Version:        1.7.0
Release:        1%{?dist}
Summary:        Flatpak metainfo banner previewer
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/aurea/rpm-aurea-appstream-mime-and-icons.patch

BuildRequires:  meson >= 0.62.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject
Requires:       python3-pillow
Requires:       python3-pybind11

%description
Aurea is a simple preview banner made to read metainfo files from Flatpak apps and represent them as they would on Flathub.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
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
%{_scalableiconsdir}/{%{app_id}.svg,io.github.cleomenezesjr.Serigy.svg}
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Tue Dec 15 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.7.0-1
- GNOME 50 runtime
- Blueprint 0.22.2
- Pillow 12.3.0
