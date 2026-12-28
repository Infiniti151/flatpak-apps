%global         app_id        io.github.tanaybhomia.DeepDive
%global         upstream_name deepdive
%global         forgeurl      https://github.com/tanaybhomia/DeepDive
%global         tag           v%{version}

Name:           deep-dive
Version:        1.2.1
Release:        1%{?dist}
Summary:        Stay focused with strict limits
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.50.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  python3-devel

Requires:       hicolor-icon-theme
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk4
Requires:       libadwaita

%description
Deep Dive is an active productivity timer built for the GNOME desktop. Based on the concept of "Submerging," it operates on the principle that deep work requires strict boundaries.

When you start a timer, you are going underwater where distractions cannot reach you. You either finish the dive, or you deliberately "Give Up" and surface early.
- Submerge Mode: Locks the timer, preventing pausing or skipping.
- Break Overlays: Forces you to take a screen break with a full-screen overlay.
- Do Not Disturb: Automatically silences system notifications during work blocks.
- Project Tracking and Stats: Logs focused time against specific projects securely on your device.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%py3_shebang_fix %{buildroot}%{_bindir}/%{upstream_name} %{buildroot}%{_datadir}/%{upstream_name}/

%check
%meson_test
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE
%doc README.md
%{_bindir}/%{upstream_name}
%{_datadir}/%{upstream_name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/*-symbolic.svg
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Fri Dec 25 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.2.1-1
- Release History View: Added a Previous Releases section in the What's New window and full version history in About.
- Built-in Alert Sounds: Added bundled notification chimes with GStreamer playback fallback when GSound is unavailable.
- Flatpak Startup Crash: Fixed a crash on launch caused by requiring GSound when the GNOME 50 runtime does not provide it.

* Sun Dec 20 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.2.0-1
- New Features
- Focus and Break Alerts: Added distinct notification messages and alert sounds when Pomodoro and break sessions finish.
- Window Memory: Deep Dive now remembers your last window dimensions and maximized state across restarts.
- What's New Dialog: Added a dedicated release notes view with separated features and bug fixes.
- Bug Fixes
- Monotonic Timer Accuracy: Replaced tick counting with monotonic clock tracking to prevent timer and stopwatch drift.
- Submerge Toast Timing: Adjusted Submerge Mode toast behavior and styling for consistent feedback.
- About Debug Info: Replaced static debug values with live OS, Python, GTK, and Libadwaita environment details.
- Donate Link Consistency: Unified the What's New support action with the main menu donate page using desktop portals.
- Flatpak DND Permissions: Added dconf sandbox permissions for System Do Not Disturb sync and cleaned up duplicate logic.

* Sat Nov 28 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.1.1-1
- Hotfix: Persistent Configuration State
- Fixed an issue in Flatpak where all user configurations and database settings were wiped upon restarting the app.
- Fixed an issue where the update banner continuously appeared after closing and reopening the app.
