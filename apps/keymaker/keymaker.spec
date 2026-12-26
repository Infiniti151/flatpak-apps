%global         app_id        io.github.tobagin.keysmith
%global         forgeurl      https://github.com/tobagin/keymaker
%global         tag           v%{version}
%global         upstream_name keysmith

Name:           keymaker
Version:        1.6.0
Release:        1%{?dist}
Summary:        Manage SSH keys easily
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/dev/apps/keymaker/fix-qr-restore-collision-loop.patch

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  valac
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0) >= 2.76
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.8
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8
BuildRequires:  pkgconfig(vte-2.91-gtk4) >= 0.70

Requires:       hicolor-icon-theme
Requires:       openssh
Requires:       qrcode

%description
Keymaker allows you to manage your SSH keys without dealing with the command line. It helps you generate new keys, view existing ones, and deploy them to servers with a simple interface.

Features:
- Generate new SSH keys (Ed25519, RSA, ECDSA)
- View and manage keys in your local directory
- Copy public keys to your clipboard
- Deploy keys to remote servers
- Update key passphrases
- Delete unused keys securely
- Modern interface built for GNOME

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
rm -rf %{buildroot}%{_datadir}/%{name}/screenshots

%find_lang %{upstream_name}

%check
%meson_test
glib-compile-schemas --dry-run --strict %{buildroot}%{_gschemasdir}/

%files -f %{upstream_name}.lang
%license LICENSE
%doc CHANGELOG.md README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_hicolordir}/scalable/actions/%{app_id}-*-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.6.0-1
- Keymaker 1.6.0 is a maintenance release moving to the GNOME 51 runtime and updating bundled libraries.
- Update to the GNOME 51 runtime
- Update bundled OpenSSH to 10.6p2
- Update bundled VTE (0.84.2), zbar (0.23.95), simdutf (9.5.0), and fast_float (8.4.0)
- Drop unused libsoup, libsecret, and webkitgtk dependencies
