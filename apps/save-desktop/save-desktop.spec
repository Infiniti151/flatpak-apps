%global         app_id        io.github.vikdevelop.SaveDesktop
%global         forgeurl      https://github.com/vikdevelop/SaveDesktop
%global         tag           %{version}
%global         upstream_name savedesktop

Name:           save-desktop
Version:        4.2
Release:        1%{?dist}
Summary:        Save your desktop configuration
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/save-desktop/rpm-private-icons.patch
Patch1:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/save-desktop/rpm-native-import.patch
Patch2:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/save-desktop/rpm-check-password.patch

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject
Requires:       7zip
Requires:       dconf

%description
Save Desktop helps you back up, restore, and synchronize your entire desktop environment with ease. It saves and imports your themes, icons, fonts, wallpapers, extensions, desktop folder, Flatpak apps and their data, as well as other desktop settings — all in one archive. Choose what to include and keep your setup consistent across devices with automatic periodic saves and synchronization.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
# Remove Devel icon
rm -f %{buildroot}%{_scalableiconsdir}/%{app_id}.Devel.svg

%find_lang %{upstream_name}
%py3_shebang_fix %{buildroot}%{_bindir}/%{upstream_name} %{buildroot}%{_datadir}/%{upstream_name}/

%check
%meson_test

%files -f %{upstream_name}.lang
%license LICENSE
%doc README.md
%{_bindir}/%{upstream_name}
%{_datadir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml
%{_mimepackagesdir}/%{app_id}.Mime.xml

%changelog
* Thu Dec 17 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.2-1
- Added support for Phosh DE
- Added an option for selecting custom files (#550)
- Improved file or folder selection; from now on it's not necessary to use Flatseal to allow permissions for selected paths
- Added an option for reseting Save Desktop configuration to default values (#549)
- Improved selection of Flatpak applications, which can now be selected even if the ~/.var/app directory is empty (#548)
- Transitioned from .sd.zip to the new .sdar extension. The internal structure remains unchanged, allowing older files to be simply renamed
- Added an option for opening Save Desktop archives from the file manager
- Added an option to include or exclude system settings (specifically DConf and .config dirs) from the configuration
- Fixed saving or importing KDE Plasma configuration by skipping an unreadable files (#563), thanks to @CGIFM
- Fixed NotADirectoryError when saving the configuration (#555), thanks to @shreyanshj10
- ... (see upstream for full release notes)
