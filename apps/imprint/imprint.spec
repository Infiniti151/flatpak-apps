%global         app_id        io.github.marcomsousa.Imprint
%global         forgeurl      https://github.com/marcomsousa/imprint
%global         tag           v%{version}

Name:           imprint
Version:        0.7.0
Release:        1%{?dist}
Summary:        Driverless network printing
License:        GPL-3.0-or-later AND CC0-1.0 AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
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
BuildRequires:  pkgconfig(cups3) >= 3.0
BuildRequires:  pkgconfig(gtk4) >= 4.16
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8
BuildRequires:  pkgconfig(poppler-glib) >= 0.80

# Printer discovery goes through the Avahi daemon (DNS-SD)
Requires:       avahi
Requires:       hicolor-icon-theme
# Resolves .local printer host names
Recommends:     nss-mdns

%description
Imprint is a GTK4 and libadwaita application, built on libcups 3, for direct
driverless IPP and IPPS network printing without PPD drivers or a CUPS daemon.
It discovers printers over mDNS, shows their status and supply levels, and
prints PDF documents with a live preview.

%prep
%forgeautosetup -p1
%cargo_prep -N

%build
export CARGO_NET_OFFLINE=false
%cargo_build
env CARGO_HOME=.cargo cargo tree -e no-build,no-dev,no-proc-macro --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
# %%cargo_install would also ship the crate sources, as there is a src/lib.rs
install -Dpm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}
install -Dpm0644 data/%{app_id}.desktop %{buildroot}%{_appsdir}/%{app_id}.desktop
install -Dpm0644 data/%{app_id}.metainfo.xml %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
install -Dpm0644 data/icons/hicolor/scalable/apps/%{app_id}.svg %{buildroot}%{_scalableiconsdir}/%{app_id}.svg
install -Dpm0644 data/icons/hicolor/symbolic/apps/%{app_id}-symbolic.svg %{buildroot}%{_symboliciconsdir}/%{app_id}-symbolic.svg
for lang in $(grep -v '^[[:space:]]*#' po/LINGUAS); do
    install -d %{buildroot}%{_datadir}/locale/${lang}/LC_MESSAGES
    msgfmt --check --strict po/${lang}.po -o %{buildroot}%{_datadir}/locale/${lang}/LC_MESSAGES/%{name}.mo
done
%find_lang %{name}

%check
export CARGO_NET_OFFLINE=false
# Unit tests only: the integration tests need ippeveprinter, Avahi and Broadway
%cargo_test -- --lib
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files -f %{name}.lang
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Jan 02 2027 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.7.0-1
- Added paper tray selection, borderless printing with hardware margin awareness, N-up layouts (2-up/4-up), odd/even page filtering, and reverse page order across Print Preview, diagnostics, and CLI (--media-source, --borderless, --nup, --page-set, --reverse), along with refreshed light and dark screenshots, improved Flathub keywords, updated translations, and CI/dependency updates.

* Mon Dec 28 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.6.0-1
- Added incremental raster streaming with mid-job cancellation, responsive HiDPI Print Preview with physical duplex sheet counts, refreshed wireless and CMYK app icons, Italian translation and localized store metadata (es, pt, fr, de, it), improved duplex/direct-PDF/multi-queue handling, and new CLI flags (--help, --version, --identify, and --json).

* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.5.2-1
- Published Imprint on Flathub, promoted Flathub installation in the documentation and release notes while keeping the signed GitHub Pages mirror as a fallback, and pinned AppStream screenshot URLs to immutable commit references.
