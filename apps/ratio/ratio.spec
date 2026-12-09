%global         app_id        com.markwyner.ratio
%global         forgeurl      https://codeberg.org/markwyner/ratio-for-linux
%global         commit        998ff7bb6e3568a060d8e8158d696aa8ab13d6d5

Name:           ratio
Version:        1.0.6
Release:        1%{?dist}
Summary:        Validate color contrast
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  forge-srpm-macros
BuildRequires:  desktop-rpm-macros
BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  appstream

Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       hicolor-icon-theme

%description
Ratio uses WCAG algorithms to validate color contrast for accessibility.
Using an eyedropper and a color picker, it shows you the contrast ratio
of your colors. You can toggle between text, large text, and non-text
(to meet WCAG Success Criteria 1.4.3, 1.4.11, and 2.4.13). I made it for
myself, but it is also my gift to you. (There’s also a macOS version available.)

%prep
%forgesetup

%build
# Nothing to compile for this noarch Python application

%install
%make_install PREFIX=%{_prefix}

%py3_shebang_fix \
    %{buildroot}%{_bindir}/%{name} \
    %{buildroot}%{_datadir}/%{name}/

# ratio.py registers icons in private directory; drop the shared copy to avoid clashes
rm -r %{buildroot}%{_hicolordir}/scalable/actions

%check
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_appsdir}/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
%{_scalableiconsdir}/%{app_id}.svg
%{_scalableiconsdir}/%{app_id}-symbolic.svg

%changelog
* Wed Dec 09 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.6-1
- Updated GTK4 window chrome to libadwaita
- Updated app icon and summary for improved Flathub listing
- Updated screenshots for Flathub listing
