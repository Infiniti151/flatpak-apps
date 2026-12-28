%global         app_id        com.mardojai.ForgeSparks
%global         forgeurl      https://github.com/rafaelmardojai/forge-sparks
%global         tag           %{version}

Name:           forge-sparks
Version:        1.1.0
Release:        1%{?dist}
Summary:        Get Git forges notifications
License:        MIT
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.63.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  git-core
BuildRequires:  gjs
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)

Requires:       gtk4
Requires:       gjs
Requires:       hicolor-icon-theme
Requires:       libadwaita

%description
Simple notifier app with support for GitLab, Github, Gitea and Forgejo.

%prep
%forgesetup

# Re-initialize git context for forge tarballs to resolve submodules
if [ ! -d ".git" ]; then
	git init -q
	git remote add origin %{forgeurl}
	git fetch -q --depth 1 origin %{tag}
	git checkout -q -f FETCH_HEAD
fi
git submodule update --init --recursive --depth 1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{app_id}

%check
%meson_test

%files -f %{app_id}.lang
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{app_id}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_hicolordir}/scalable/status/%{app_id}-*-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Dec 28 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.0-1
- Ported to TypeScript
- Use new GNOME 48 shortcuts dialog
- Fixes and improvements for Forgejo notifications
- Performance improvements for notification fetching and updates
- Bug fixes

* Fri Nov 27 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.1-1
- Bug fixes
