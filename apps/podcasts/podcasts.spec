%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              org.gnome.Podcasts
%global         upstream_name       gnome-podcasts
%global         tag                 %{version}

Name:           podcasts
Version:        26.0
Release:        1%{?dist}
Summary:        Listen to your favorite shows
License:        GPL-3.0-or-later AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT AND MPL-2.0 AND OpenSSL AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps
URL:            https://gitlab.gnome.org/World/podcasts

BuildRequires:  meson >= 1.4
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  cargo
BuildRequires:  cargo-vendor-filterer
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  gettext
BuildRequires:  git-core
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
BuildRequires:  pkgconfig(gio-2.0) >= 2.76
BuildRequires:  pkgconfig(glib-2.0) >= 2.76
BuildRequires:  pkgconfig(gstreamer-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-audio-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-bad-audio-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-base-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-play-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-plugins-bad-1.0) >= 1.22
BuildRequires:  pkgconfig(gstreamer-plugins-base-1.0) >= 1.22
BuildRequires:  pkgconfig(gtk4) >= 4.15.3
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8.alpha
BuildRequires:  pkgconfig(sqlite3) >= 3.20
BuildRequires:  pkgconfig(openssl) >= 1.0

Requires:       gstreamer1
Requires:       gstreamer1-plugins-base
Requires:       gstreamer1-plugins-good
Requires:       glib-networking
Requires:       hicolor-icon-theme

Recommends:     gstreamer1-plugin-libav

%description
Play, update, and manage your podcasts from a lightweight interface that seamlessly integrates with GNOME. Podcasts can play various audio formats and remember where you stopped listening. You can subscribe to shows via RSS/Atom, iTunes, and Soundcloud links. Subscriptions from other apps can be imported via OPML files.

%prep
rm -rf %{name}-%{version}
git clone --depth 1 --branch %{tag} %{url}.git %{name}-%{version}
rm -rf %{name}-%{version}/.git
%setup -T -D -n %{name}-%{version}

%conf
%meson

%build
%meson_build
env CARGO_HOME=%{_vpath_builddir}/cargo-home cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install
# Development-profile icon is installed unconditionally by upstream
rm %{buildroot}%{_scalableiconsdir}/%{app_id}.Devel.svg
%find_lang %{upstream_name}

%check
# cargo-test skipped: rebuilds in the test profile (~5 min) and has a feed test that fails in CI (likely needs network)
%meson_test validate-desktop 'Validate schema file' validate-metainfo

%files -f %{upstream_name}.lang
%license LICENSE LICENSE.dependencies
%doc CHANGELOG.md README.md changelog.txt
%{_bindir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sun Dec 13 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 26.0-1
- A big release! Some of the major additions:
- Nextcloud sync
- Filtering and sorting of the episode list
- Episode queue
- Restore last played episode on startup
- On top of that we have various bug fixes, translation updates, and UI improvements!

* Sat Dec 12 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 25.3-1
- Episode chapters are here! Additionally this release comes with minor performance improvements, and interface polish including description styling and the new shortcuts dialog.
