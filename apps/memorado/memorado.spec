%global         app_id        im.bernard.Memorado
%global         forgeurl      https://github.com/wbernard/Memorado
%global         tag           %{version}

Name:           memorado
Version:        0.7
Release:        1%{?dist}
Summary:        Memorize anything
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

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
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.9
BuildRequires:  pkgconfig(libadwaita-1) >= 1.2

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject

%description
Learn using spaced repetition. Create cards with a question and answer, and practice with them.

Great for learning new languages, memorizing terms and definitions, or anything else you want to get better at. Create or import decks, practice them, or export to share them with friends.

%prep
%forgeautosetup -p1
# Fix appstream option
sed -i 's/--nonet/--no-net/' data/meson.build
# Fix execute permissions
sed -i "s/install_mode: 'r-xr--r--'/install_mode: 'rwxr-xr-x'/g" src/meson.build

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
* Wed Dec 16 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.7-1
- Better handling for longer text on cards.
