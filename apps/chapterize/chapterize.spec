%global         app_id            page.codeberg.snensmens.Chapterize
%global         forgeurl          https://codeberg.org/snensmens/chapterize
%global         tag               %{version}
%global         python_ffmpeg_ver 2.0.12

Name:           chapterize
Version:        2026.0.6
Release:        1%{?dist}
Summary:        Create and edit audiobooks
License:        GPL-3.0-or-later AND MIT
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
# python-ffmpeg is not in Fedora 45; bundle the pure-Python wheel
Source1:        https://files.pythonhosted.org/packages/py3/p/python_ffmpeg/python_ffmpeg-%{python_ffmpeg_ver}-py3-none-any.whl

BuildRequires:  meson >= 0.62.0
BuildRequires:  appstream
BuildRequires:  blueprint-compiler
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       python3-gobject
Requires:       python3-ee
Requires:       python3-typing-extensions
Requires:       %{_bindir}/ffmpeg

Provides:       bundled(python3dist(python-ffmpeg)) = %{python_ffmpeg_ver}

%description
Chapterize helps you to create and edit m4b audiobooks with embedded chapters.
- Create and edit m4b audiobooks with embedded chapters and metadata
- Generate chapters from filenames, durations or embedded chapters
- Merge and split chapters
- Rename chapters in batch
- Search metadata online
- Control output bitrate and channels

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}

# Install the bundled python-ffmpeg wheel into the buildroot
pip3 install --no-deps --no-index --ignore-installed --root-user-action=ignore --prefix=%{buildroot}%{_prefix} %{SOURCE1}

%py3_shebang_fix %{buildroot}%{_bindir}/%{name} %{buildroot}%{_datadir}/%{name}/

%check
%meson_test

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}
%{python3_sitelib}/ffmpeg/
%{python3_sitelib}/python_ffmpeg-*.dist-info/
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Sun Dec 13 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 2026.0.6-1
- Existing files are now allowed to be overwritten
- Saving edits to an audiobook will now save directly to the file
- Description has been added as a Metadata field
- Chapterize now remembers the last used search provider
- Bug Fixes and UI improvements
