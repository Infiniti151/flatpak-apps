%global         app_id        fr.sgued.ten_forward
%global         forgeurl      https://codeberg.org/sgued/ten-forward
%global         tag           v%{version}

Name:           ten-forward
Version:        26.12
Release:        1%{?dist}
Summary:        Request port forwarding from your gateway with NAT-PMP
License:        AGPL-3.0-only AND Apache-2.0 AND MIT AND MPL-2.0 AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  cargo-rpm-macros
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
# The xdgen build dependency is fetched from a git repository
BuildRequires:  git-core
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8

Requires:       hicolor-icon-theme

Recommends:     adwaita-icon-theme

%description
Ten Forward is a graphical tool that asks your gateway to forward ports using the
NAT-PMP protocol. You can keep several mapping configurations and request each one
separately, which makes it easy to host a local game server (Minecraft LAN, Mindustry,
Stardew Valley and so on) that people can reach from the internet. It has been tested
with ProtonVPN and should work with any gateway that supports NAT-PMP.

%prep
%forgeautosetup -p1
export CARGO_NET_OFFLINE=false
# -N: keep crates.io as the registry (no system registry or vendoring)
%cargo_prep -N
# Fetch all crates, including the xdgen git dependency, as pinned in Cargo.lock
%{__cargo} fetch --locked

%build
export CARGO_NET_OFFLINE=false
# build.rs also writes the desktop file and metainfo to target/xdgen
%cargo_build
%{__cargo} tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
export CARGO_NET_OFFLINE=false
%cargo_install
install -Dpm 0644 target/xdgen/%{app_id}.desktop %{buildroot}%{_appsdir}/%{app_id}.desktop
install -Dpm 0644 target/xdgen/%{app_id}.metainfo.xml %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
install -Dpm 0644 assets/icon.svg %{buildroot}%{_scalableiconsdir}/%{app_id}.svg

%check
# Upstream has no unit tests, so only the generated files are validated
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
%{_scalableiconsdir}/%{app_id}.svg

%changelog
* Tue Dec 15 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 26.12-1
- Update dependencies.
- Translate metadata.
