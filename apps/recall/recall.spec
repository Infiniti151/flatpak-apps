%global         app_id        io.github.basshift.Recall
%global         forgeurl      https://github.com/basshift/Recall
%global         commit        0642972de3782782527a3538ad0e7fc7da3a424e

Name:           recall
Version:        1.0.0
Release:        1%{?dist}
Summary:        Memory game built with Rust, GTK4 and libadwaita
License:        MIT AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  gcc
BuildRequires:  cargo-rpm-macros
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.7
BuildRequires:  pkgconfig(pangocairo)

Requires:       hicolor-icon-theme

%description
Recall is a memory game built with Rust, GTK4, and libadwaita that starts calm
and grows into a sharp challenge. Classic, Trio, and Infinite modes begin
readable and become more demanding at higher difficulties.

%prep
%forgeautosetup -p1
rm -rf vendor
# Upstream only looks in /app/share/locale (Flatpak); point it at the system path
sed -i 's|/app/share/locale|%{_datadir}/locale|' src/i18n.rs
grep -q '"%{_datadir}/locale"' src/i18n.rs
%cargo_prep -N

%build
export CARGO_NET_OFFLINE=false
export GETTEXT_SYSTEM=1
%cargo_build
env CARGO_HOME=.cargo cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
export CARGO_NET_OFFLINE=false
export GETTEXT_SYSTEM=1
%cargo_install
install -Dpm0644 data/icons/hicolor/scalable/apps/%{app_id}.svg %{buildroot}%{_scalableiconsdir}/%{app_id}.svg
install -Dpm0644 data/%{app_id}.desktop %{buildroot}%{_appsdir}/%{app_id}.desktop
install -Dpm0644 data/%{app_id}.metainfo.xml %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
for lang in $(cat po/LINGUAS); do
    install -d %{buildroot}%{_datadir}/locale/${lang}/LC_MESSAGES
    msgfmt po/${lang}.po -o %{buildroot}%{_datadir}/locale/${lang}/LC_MESSAGES/%{app_id}.mo
done
%find_lang %{app_id}

%check
export CARGO_NET_OFFLINE=false
export GETTEXT_SYSTEM=1
%cargo_test
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files -f %{app_id}.lang
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Wed Dec 09 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.0-1
- Added a proper preferences flow and an in-app how-to experience with dedicated slides
- Refined the local score dialog with a more native libadwaita layout and better empty states
- Polished board feedback, match dimming, and victory transitions for smoother visual flow
- Rebalanced previews and penalties, especially in Trio and higher difficulties
- Improved the onboarding flow with clearer progression across modes and difficulty cues
- Hardened local records and continue-run data loading against corrupted or partial files
- Expanded UI copy coverage and cleaned up remaining i18n and runtime presentation issues