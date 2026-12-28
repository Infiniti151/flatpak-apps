%global         app_id     re.sonny.Retro
%global         forgeurl   https://github.com/sonnyp/Retro
%global         tag        v%{version}

Name:           retro
Version:        2.2
Release:        1%{?dist}
Summary:        Customizable clock widget
License:        GPL-3.0-only AND ISC AND OFL-1.1
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

%forgemeta
URL:            %{forgeurl}
Source0:        %{forgesource}

BuildArch:      noarch

BuildRequires:  blueprint-compiler
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  git-core
BuildRequires:  gjs
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(gtksourceview-5)
BuildRequires:  pkgconfig(libadwaita-1)

Requires:       gjs
Requires:       gtk4
Requires:       gtksourceview5
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       libportal

Provides:       bundled(troll)

%description
Retro is a digital segment clock that can be customized with CSS. It can be
used in the background, maximized or as an always on top widget.

%prep
%forgesetup

# Initialize Git context to fetch submodules
if [ ! -d ".git" ]; then
    git init -q
    git remote add origin %{forgeurl}
    git fetch -q --depth 1 origin %{tag}
    git checkout -q -f FETCH_HEAD
fi
git submodule update --init --recursive

# Apply RPM-specific patches after the checkout
%autopatch -p1

# Load the gresource from datadir instead of next to the launcher
sed -i 's|file\.resolve_relative_path("\.\./%{app_id}\.src\.gresource")\.get_path()|"%{_datadir}/%{name}/%{app_id}.src.gresource"|' src/bin.js
cp -p troll/LICENSE LICENSE.troll

%build
# The Makefile only has dev/flatpak targets, so do what the Flatpak manifest does
gjs -m troll/gjspack/src/cli.js --appid=%{app_id} --no-executable src/main.js build

%install
install -Dpm0755 src/bin.js %{buildroot}%{_bindir}/%{app_id}
install -Dpm0644 build/%{app_id}.src.gresource -t %{buildroot}%{_datadir}/%{name}/
install -Dpm0644 data/app.desktop %{buildroot}%{_appsdir}/%{app_id}.desktop
install -Dpm0644 data/app.metainfo.xml %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
install -Dpm0644 data/app.gschema.xml %{buildroot}%{_gschemasdir}/%{app_id}.gschema.xml
install -Dpm0644 data/icon.svg %{buildroot}%{_scalableiconsdir}/%{app_id}.svg
install -Dpm0644 data/icon-symbolic.svg %{buildroot}%{_symboliciconsdir}/%{app_id}-symbolic.svg
install -Dpm0644 data/fonts-DSEG_v046/*/*.ttf -t %{buildroot}%{_fontsdir}/%{name}-dseg/

%check
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
glib-compile-schemas --strict --dry-run %{buildroot}%{_gschemasdir}

%files
%license COPYING LICENSE.troll
%doc README.md
%{_bindir}/%{app_id}
%{_datadir}/%{name}/
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml
%{_fontsdir}/%{name}-dseg/

%changelog
* Tue Dec 22 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 2.2-1
- Use GNOME Platform 49
