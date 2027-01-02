%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              page.codeberg.petsoi.coronet
%global         forgeurl            https://codeberg.org/petsoi/coronet
%global         tag                 v%{version}

Name:           coronet
Version:        1.0.1
Release:        1%{?dist}
Summary:        Place crowns in a logic puzzle
License:        GPL-3 AND Apache-2.0 AND MIT AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 1.1.0
BuildRequires:  appstream
BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(gio-2.0) >= 2.66
BuildRequires:  pkgconfig(glib-2.0) >= 2.66
BuildRequires:  pkgconfig(gtk4) >= 4.20
BuildRequires:  pkgconfig(libadwaita-1) >= 1.9

Requires:       hicolor-icon-theme

%description
Coronet is a logic puzzle game. The grid is divided into colored regions; place exactly one crown in every row, every column, and every colored region, with no two crowns touching, not even diagonally.

Left-click a cell to place or remove a crown, drag a crown to move it, right-click (or long-press on touch) to mark a cell you've deduced can't hold one. Crowns that break a rule are outlined in red.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build
env CARGO_HOME=%{_vpath_builddir}/cargo-home cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install
%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license LICENSE LICENSE.dependencies
%doc readme.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Jan 02 2027 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.1-1
- Pause and resume the timed game with the Space key. The paused board fades into the background, and the board colors have more contrast in the light and dark styles.

* Tue Dec 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 1.0.0-1
- Play against the clock: an optional timed game with a stopwatch, a pause button and the ten best times for each puzzle. The rook is easier on the eye, and the new game menu fits narrow screens.

* Fri Dec 25 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.9.2-1
- Set or remove several X marks in one drag, clear the whole board, or let the game mark the fields that can't take a piece. The piece symbols on mixed boards are easier to see.

* Fri Dec 25 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.9.1-1
- Show attacks with arrows alone, and outline a region that holds too many pieces.

* Thu Dec 24 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.9.0-1
- New boards with rooks, bishops, knights and mixed pieces, grouped by difficulty. Arrows and frames show which rules are broken.

* Fri Nov 13 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.8.1-1
- Shrink the app size by letting GTK render the crown images.

