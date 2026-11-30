%global         app_id        io.github.swordpuffin.hunt
%global         upstream_name hunt
%global         forgeurl      https://github.com/SwordPuffin/Hunt
%global         tag           v%{version}

Name:           hunt-game
Version:        1.1.5
Release:        1%{?dist}
Summary:        Find every word
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/hunt-game/rpm-rename-binary.patch
Patch1:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/hunt-game/rpm-add-icon-path.patch

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glib2-devel
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject

%description
Hunt is an easy word search game. You can play with or without a timer, or a blitz mode, where you must find each individual word in a much smaller length of time.

Hunt это простая игра для поиска слов. Вы можете играть с таймером или без, а также в блиц-режиме, где нужно найти каждое отдельное слово маленький промежуток времени.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{upstream_name}
%py3_shebang_fix %{buildroot}%{_bindir}/%{name} %{buildroot}%{_datadir}/%{upstream_name}/

# Keep the generic-named icons private so they can't clash with other packages (see Patch1)
mkdir -p %{buildroot}%{_datadir}/%{upstream_name}/icons/hicolor/scalable
mv %{buildroot}%{_hicolordir}/scalable/actions %{buildroot}%{_datadir}/%{upstream_name}/icons/hicolor/scalable/

%check
%meson_test

%files -f %{upstream_name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Nov 30 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.5-1
- Hunt v1.1.5
- Changes:
- Update runtime to current
