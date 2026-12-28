%global         forgeurl      https://github.com/vtrlx/LuaGObject
%global         upstream_name LuaGObject
%global         tag           %{version}

Name:           lua-gobject
Version:        0.10.5
Release:        1%{?dist}
Summary:        Dynamic Lua bindings to GObject-Introspection libraries
License:        MIT

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  lua-devel
BuildRequires:  pkgconfig(girepository-2.0) >= 2.80

# Cairo bindings need the Cairo typelib and cairo-gobject
Requires:       gobject-introspection
Requires:       cairo-gobject

%description
%{upstream_name} dynamically generates Lua bindings to libraries that support
GObject-Introspection, such as GTK, libadwaita, GLib, Gio and Pango. It is
a fork of LGI.

%prep
%forgeautosetup -p1

%conf
%meson -Dtests=false

%build
%meson_build

%install
%meson_install

%files
%license LICENSE
%doc README.md
%{lua_pkgdir}/%{upstream_name}.lua
%{lua_pkgdir}/%{upstream_name}/
%{lua_libdir}/%{upstream_name}/

%changelog
* Mon Nov 30 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.10.5-1
- Fixes an issue preventing LuaGObject from working with GLib version 2.87 and later