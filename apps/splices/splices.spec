%global         app_id        io.github.swordpuffin.splices
%global         forgeurl      https://github.com/SwordPuffin/Splices
%global         tag           v%{version}

Name:           splices
Version:        1.1.3
Release:        1%{?dist}
Summary:        A word making game
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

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

%description
A small time killer where you make words out of randomly generated letters. You can play in either free play mode, timed, or length mode where the goal is maximize the size of the words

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
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Nov 30 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.3-1
- Splices v1.1.3
- Changes:
- Added Dutch translations
- Change spell check system to use libspelling
- Use spacebar to submit words instead of 'w' key
- Remove unnecessary network access
