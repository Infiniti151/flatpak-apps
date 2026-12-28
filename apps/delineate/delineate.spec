%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              io.github.seadve.Delineate
%global         forgeurl            https://github.com/SeaDve/Delineate
%global         tag                 v%{version}

Name:           delineate
Version:        0.1.2
Release:        1%{?dist}
Summary:        View and edit graphs
License:        GPL-3.0-or-later AND CC0-1.0 AND EPL-1.0 AND MIT AND ISC AND Apache-2.0 AND BSD-3-Clause AND (Unlicense OR MIT)
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Source1:        https://registry.npmjs.org/d3/-/d3-7.9.0.tgz
Source2:        https://registry.npmjs.org/@hpcc-js/wasm/-/wasm-2.20.0.tgz
Source3:        https://registry.npmjs.org/d3-graphviz/-/d3-graphviz-5.6.0.tgz
Source4:        https://gitlab.com/graphviz/graphviz/-/raw/12.1.0/LICENSE#/LICENSE.graphviz

BuildRequires:  meson >= 0.59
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
BuildRequires:  pkgconfig(gtk4) >= 4.15.3
BuildRequires:  pkgconfig(gtksourceview-5) >= 5.11
BuildRequires:  pkgconfig(libadwaita-1) >= 1.6
BuildRequires:  pkgconfig(webkitgtk-6.0) >= 2.43

Requires:       hicolor-icon-theme

Provides:       bundled(npm(d3)) = 7.9.0
Provides:       bundled(npm(@hpcc-js/wasm)) = 2.20.0
Provides:       bundled(npm(d3-graphviz)) = 5.6.0

%description
Delineate provides facilities to edit and draw graphs specified in the DOT language It is designed to be a simple and intuitive tool for creating and editing graphs, with a focus on the user experience.

The main features of Delineate include the following:
- 🖼️ Live and interactive preview of the graph as you type
- ⏺️ Multiple Graphviz layout engines support
- 📝 Fully-featured DOT language editor
- 📦 Export graph as PNG, SVG, or JPEG

%prep
%forgeautosetup -p1

# index.html loads d3, hpcc-js wasm and d3-graphviz from node_modules.
# Unpack the prebuilt npm tarballs, at the versions locked by d3-graphviz 5.6.0,
# and move the graph view from /usr/src to the data directory
mkdir -p js/{d3,wasm,d3-graphviz}
tar -xf %{SOURCE1} -C js/d3 --strip-components=1
tar -xf %{SOURCE2} -C js/wasm --strip-components=1
tar -xf %{SOURCE3} -C js/d3-graphviz --strip-components=1
sed -i "s|^graphviewsrcdir = .*|graphviewsrcdir = prefix / get_option('datadir') / '%{name}/graph_view'|" meson.build

# The license files share a name, so give each a distinct one
cp -p js/d3/LICENSE LICENSE.d3
cp -p js/wasm/LICENSE LICENSE.hpcc-js-wasm
cp -p js/d3-graphviz/LICENSE LICENSE.d3-graphviz
cp -p %{SOURCE4} LICENSE.graphviz

sed -i "s|^graphviewsrcdir = .*|graphviewsrcdir = prefix / get_option('datadir') / '%{name}/graph_view'|" meson.build

%conf
%meson

%build
%meson_build
env CARGO_HOME=%{_vpath_builddir}/cargo-home cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install

# Meson doesn't install the JavaScript libraries, so copy them to the
# relative paths that index.html expects
d=%{buildroot}%{_datadir}/%{name}/graph_view/d3-graphviz
install -Dpm0644 js/d3/dist/d3.js $d/node_modules/d3/dist/d3.js
install -Dpm0644 js/wasm/dist/graphviz.umd.js $d/node_modules/@hpcc-js/wasm/dist/graphviz.umd.js
install -Dpm0644 js/d3-graphviz/build/d3-graphviz.js $d/build/d3-graphviz.js

%find_lang %{name}

%check
%meson_test
glib-compile-schemas --dry-run --strict %{buildroot}%{_gschemasdir}/

%files -f %{name}.lang
%license COPYING LICENSE.dependencies
%license LICENSE.d3 LICENSE.hpcc-js-wasm LICENSE.d3-graphviz LICENSE.graphviz
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.1.2-1
- This release contains minor changes:
- Updated UI
- Updated translations
