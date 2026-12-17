%global         app_id        io.github.ryonakano.louper
%global         forgeurl      https://github.com/ryonakano/louper
%global         tag           %{version}

Name:           louper
Version:        3.2.0
Release:        1%{?dist}
Summary:        Magnify the selected text
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.58.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0) >= 2.74
BuildRequires:  pkgconfig(gtk4) >= 4.12
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8

Requires:       hicolor-icon-theme

%description
A text magnification app that helps you zoom the selected text.

Select the text you want to magnify and just launch the app! The app shows the selected text in huge size.

Other features include:
- Select some part of the magnified text and press Ctrl+C or perform secondary click to copy it
- Press Esc or Ctrl+Q to close the app

%prep
%forgeautosetup -p1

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
%{_bindir}/%{app_id}
%{_appsdir}/%{app_id}.desktop
%{_hicolordir}/*/apps/%{app_id}.png
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Thu Dec 17 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 3.2.0-1
- Drop unfocus-to-close feature, update the label text every time when the window gets focused instead
          to avoid the feature triggered unexpectedly when opening the about dialog.
