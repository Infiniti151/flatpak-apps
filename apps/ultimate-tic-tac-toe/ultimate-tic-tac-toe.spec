%global         app_id        io.github.nokse22.ultimate-tic-tac-toe
%global         forgeurl      https://github.com/Nokse22/ultimate-tic-tac-toe
%global         tag           v%{version}

Name:           ultimate-tic-tac-toe
Version:        1.1.0
Release:        1%{?dist}
Summary:        (Tic Tac Toe)²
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
Play with your friends or against the algorithm. You can read the rules in the game.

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
* Tue Dec 22 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.0-1
- Update GNOME runtime
