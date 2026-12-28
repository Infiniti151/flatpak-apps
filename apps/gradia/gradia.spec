%global         app_id        be.alexandervanhee.gradia
%global         forgeurl      https://github.com/AlexanderVanhee/Gradia
%global         commit        3ac3d8170233c835ea6b69f608a3d773c90950bb

Name:           gradia
Version:        1.14.0
Release:        1%{?dist}
Summary:        Annotate your screenshots
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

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
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.12.0
BuildRequires:  pkgconfig(gtksourceview-5)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5.0
BuildRequires:  pkgconfig(pygobject-3.0) >= 3.48.0
BuildRequires:  python3-devel

Requires:       gtk4
Requires:       libadwaita
Requires:       gtksourceview5
Requires:       libsoup3
Requires:       libportal
Requires:       graphene
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       python3-pillow
Requires:       python3-pytesseract
Requires:       tesseract
Requires:       tesseract-langpack-eng
Requires:       hicolor-icon-theme
Requires:       curl

%description
Gradia helps you get your screenshots ready for sharing, whether quickly with friends or colleagues, or professionally with the entire world.

Key features:
- Ten annotation modes, including text, arrow, and censor
- Optional image and gradient backgrounds
- Image settings like shadow, padding, and auto-balance
- Quick upload flow to easily share images via services like Imgur
- Convert code snippets into clean high-resolution images

%prep
%forgeautosetup -p1
sed -i \
  -e "s|'/app/bin/tesseract'|'%{_bindir}/tesseract'|" \
  -e "s|'/app/share/tessdata'|'%{_datadir}/tesseract/tessdata'|" \
  meson.build

# Upstream has no 1.14.0 provider list yet; use 1.13.0
sed -i 's|upload-providers/{rel_ver}\.json|upload-providers/1.13.0.json|' \
  %{name}/ui/provider_selection_window.py \
  %{name}/ui/preferences/provider_selection_window.py

%conf
%meson

%build
%meson_build

%install
%meson_install

# The Imgur upload command needs XDG_CONFIG_HOME, which is often unset outside Flatpak
sed -i '/^import os$/a os.environ["XDG_CONFIG_HOME"] = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")' \
  %{buildroot}%{_bindir}/%{name}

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
%{_fontsdir}/{Caveat-VariableFont_wght.ttf,LICENSE-OFL.txt}
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Thu Dec 10 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.14.0-1
- Update to the GNOME 51 runtime
