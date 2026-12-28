%global         app_id        io.github.justinrdonnelly.bouncer
%global         forgeurl      https://github.com/justinrdonnelly/bouncer
%global         tag           %{version}

Name:           bouncer
Version:        51.1.0
Release:        1%{?dist}
Summary:        Keep the riffraff out
License:        MPL-2.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.12.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  gjs
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       gjs
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       libportal

%description
Bouncer is an application to help you choose the correct firewall zone for wireless connections. When you connect to a new network, a window opens prompting you for what kind of network (eg home, public, work) it is. When you choose the network type, it is associated with that network and automatically used in the future.

NetworkManager and firewalld are required. If you don't use those, you can't use Bouncer. Fedora uses both by default. Other distributions may not.

Additional setup is required after installation. See the applicable section for your distribution. Once the setup is done, start Bouncer and confirm your system is configured correctly. Then click the Monitor button to begin using Bouncer. After that, it will start automatically when you log in.

Fedora
- For Fedora, everything just works! Just start Bouncer to confirm, and click the Monitor button to begin using Bouncer.

Ubuntu
- Uninstall ufw: sudo apt remove ufw
- Install firewalld: sudo apt install firewalld
- By default, polkit is configured to not let regular users set the zone for a connection. The simplest way to change this is to add users to the netdev group (eg usermod -a -G netdev justin). Alternatively, you can create a custom polkit rule for the org.freedesktop.NetworkManager.settings.modify.system action (how to create custom polkit rules is beyond the scope of this document and is left as an exercise for the reader).
- Start Bouncer and confirm your system is configured correctly. Then click the Monitor button to begin using Bouncer.

Debian
- Install firewalld: sudo apt install firewalld
- By default, polkit is configured to not let regular users set the zone for a connection. The simplest way to change this is to add users to the netdev group (eg usermod -a -G netdev justin). Alternatively, you can create a custom polkit rule for the org.freedesktop.NetworkManager.settings.modify.system action (how to create custom polkit rules is beyond the scope of this document and is left as an exercise for the reader).
- Start Bouncer and confirm your system is configured correctly. Then click the Monitor button to begin using Bouncer.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{app_id}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Wed Dec 16 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 51.1.0-1
- Display network names containing special characters correctly
- Keep prompting for networks whose firewall zone could not be set
- Change the correct network's firewall zone after NetworkManager restarts
- Allow the dashboard to reopen after it is closed while monitoring
- Avoid increasing memory use when reopening the dashboard
- Keep remembered networks consistent when saving changes at the same time
- Stop monitoring startup and reset dashboard status if remembered networks cannot be loaded
- Prevent duplicate dashboards when opening Bouncer repeatedly during startup
- Keep startup and monitoring unavailable when required firewalld queries fail
- Avoid duplicate firewall zones in zone selection lists
- ... (see upstream for full release notes)

* Sun Nov 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 51.0.0-1
- Use GNOME 51
- Improve dashboard navigation in narrow windows
