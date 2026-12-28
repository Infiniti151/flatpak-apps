%global         app_id           ca.vlacroix.Tally
%global         forgeurl         https://codeberg.org/vtrlx/tally
%global         tag              %{version}

Name:           tally
Version:        1.0
Release:        1%{?dist}
Summary:        Count anything
License:        GPL-3.0-or-later

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  gettext
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(lua)

Requires:       lua-gobject
Requires:       gtk4
Requires:       libadwaita >= 1.8

%description
Keep, categorize, and organize a list of %{name} counters.

%prep
%forgeautosetup -p1
# Replace Flatpak-only /app paths with system paths and fall back to ~/.config when XDG_CONFIG_HOME is unset
sed -i 's|/app/data/%{name}.gresource|%{_datadir}/%{name}/%{name}.gresource|' main.lua
sed -i 's|"/app/share/locale"|"%{_datadir}/%{name}/locale"|' main.c
sed -i 's|/app/lib/lua|%{_libdir}/lua|g; s|/app/share/lua|%{_datadir}/lua|g' main.lua
sed -i 's|^local cfgdir = os.getenv "XDG_CONFIG_HOME"$|local cfgdir = os.getenv "XDG_CONFIG_HOME" or (os.getenv "HOME" .. "/.config")|' main.lua

%build
mos=""
for po in po/*.po; do
    lang=$(basename "$po" .po)
    mos="$mos locale/$lang/LC_MESSAGES/messages.mo"
done
%make_build PREFIX=%{_prefix} %{name} data/%{name}.gresource $mos

%install
# The Makefile's `cp -r locale $(PREFIX)/share` needs share/ to exist already
mkdir -p %{buildroot}%{_datadir}
make PREFIX=%{buildroot}%{_prefix} install

# Relocate the Makefile's non-standard locations into a private data dir
mkdir -p %{buildroot}%{_datadir}/%{name}
mv %{buildroot}%{_prefix}/data/%{name}.gresource %{buildroot}%{_datadir}/%{name}/
rmdir %{buildroot}%{_prefix}/data
mv %{buildroot}%{_datadir}/locale %{buildroot}%{_datadir}/%{name}/locale

%files
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Mon Nov 30 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0-1
- The application's layout has been updated for ease-of-use.
- Various minor bugs and inconsistencies have been fixed.
