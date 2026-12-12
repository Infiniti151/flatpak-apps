%global         app_id        nl.andreasknoben.Laser
%global         forgeurl      https://codeberg.org/andreasknoben/laser
%global         tag           v%{version}

Name:           laser
Version:        0.5.1
Release:        1%{?dist}
Summary:        Rip CDs with ease
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.0.0
BuildRequires:  ninja-build
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glib2-devel
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  libappstream-glib
BuildRequires:  python3-devel
BuildRequires:  libcdio-devel
BuildRequires:  cdparanoia-devel
BuildRequires:  gstreamer1-plugins-base-devel
BuildRequires:  libdiscid-devel
BuildRequires:  swig
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       cdrdao
Requires:       cd-discid
Requires:       gstreamer1-plugins-ugly
Requires:       python3
Requires:       python3-gobject
Requires:       python3-pycdio
Requires:       python3-discid
Requires:       python3-musicbrainzngs

%description
Laser is a simple CD ripper program developed for the GNOME desktop.

Features:
- Automatically retrieve CD information
- Rip tracks to aac, flac, mp3, opus, or wav
- Rip CDs to image formats with cue sheet
- Download and embed album cover art
- Modern design using Libadwaita and GTK4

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

%check
%meson_test

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/*.desktop
%{_scalableiconsdir}/*.svg
%{_symboliciconsdir}/*.svg
%{_gschemasdir}/*.gschema.xml
%{_dbusservicesdir}/*.service
%{_metainfodir}/*.metainfo.xml


%changelog
* Sat Dec 12 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.5.1-1
- Bug fixes:
- Added test suite (courtesy of Bernhard Steinheber)
- Fixed track numbers and counts (Bernhard Steinheber)
- Fixed mistakes in rip button enable/disable logic (Bernhard Steinheber)

* Fri Sep 04 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.5.0-1
- New features:
- Rip to binary or audio images with cue file
- Introduced MP3 variable bitrate option
- Introduced FLAC compression level option
- New app icon! Thanks to gnoman and Jakub Steiner
- Improvements:
- Rip from mixed CDs
- Added overall rip progress bar (thanks to tduarte)
- Accessibility improvements
- Reintroduced refresh button
- ... (see upstream for full release notes)

