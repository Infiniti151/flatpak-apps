%global         forgeurl      https://github.com/OpenPrinting/libcups
%global         tag           v%{version}

Name:           libcups3
Version:        3.0.5
Release:        1%{?dist}
Summary:        OpenPrinting CUPS library, version 3
License:        Apache-2.0 WITH LLVM-exception AND Zlib
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  forge-srpm-macros
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(avahi-client)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(zlib)

%description
The CUPS library version 3, providing the C API for HTTP and IPP
communication. It is not compatible with libcups 2 and installs alongside it.
The command line tools are left out, as they clash with the CUPS 2 packages.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
Headers, library link and pkg-config file for building against %{name}.

%prep
%forgeautosetup -p1

%conf
# The Makefiles link the shared library with DSOFLAGS, not LDFLAGS
export DSOFLAGS="%{build_ldflags}"
# %%configure sets includedir to /usr/include, where the headers would clash
# with cups-devel, so override it
%configure --includedir=%{_includedir}/%{name} --with-dnssd=avahi --with-tls=gnutls

%build
# Build the library only: the tools need the PDFio submodule, which the
# GitHub tag archive does not include
%make_build -C cups

%install
make -C cups install BUILDROOT=%{buildroot}
install -Dpm0644 cups3.pc %{buildroot}%{_libdir}/pkgconfig/cups3.pc
rm -f %{buildroot}%{_libdir}/%{name}.a

%files
%license LICENSE NOTICE
%doc README.md CHANGES.md
%{_libdir}/%{name}.so.3

%files devel
%{_includedir}/%{name}/
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/cups3.pc

%changelog
* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 3.0.5-1
- Security: fixed a crash from NULL strings in the IPP parser (GHSA-x75c-fjjg-wmmp)
- Hardened the HTTP parser: unknown transfer encodings are rejected,
  Content-Length is validated, trailers and chunk extensions are skipped
- Stripped trailing whitespace from HTTP header values
- Made the IPP file and message parsers use the same nesting limit
- Updated site certificate validation and fixed validation of CSRs
- Fixed SYSTEM crypto policy options for GnuTLS
- Fixed DNS-SD unquoting when listing destinations
- Fixed language identifiers for name and text values with a language
- Fixed error handling when generating random data for JWT and OAuth
- Fixed a memory leak when HTTP content coding is interrupted
- ... (see upstream for full release notes)