%global         debug_package %{nil}
%global         app_id          io.github.hkdb.Aerion

Name:           aerion
Version:        0.3.8
Release:        1%{?dist}
Summary:        Lightweight open-source email client for Linux
License:        Apache-2.0
URL:            https://github.com/hkdb/aerion
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

ExclusiveArch:  x86_64

Source0:        %{url}/releases/download/v%{version}/aerion-v%{version}-linux-x86_64
Source1:        https://raw.githubusercontent.com/hkdb/aerion/main/brand/icon-beautyline.png
Source2:        https://raw.githubusercontent.com/hkdb/aerion/main/build/linux/aerion.desktop
Source3:        https://raw.githubusercontent.com/hkdb/aerion/main/LICENSE
Source4:        https://raw.githubusercontent.com/hkdb/aerion/main/README.md

BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros

Requires:       hicolor-icon-theme

%description
Aerion is a modern, lightweight email client inspired by Geary, focused on resource efficiency and a clean user experience.

%prep
for src in %{sources}; do
    cp "$src" .
done

%build
# No-op: packaging a prebuilt binary

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_appsdir}
mkdir -p %{buildroot}%{_hicolordir}/256x256/apps

install -m 755 %{name}-v%{version}-linux-x86_64 %{buildroot}%{_bindir}/%{name}
install -m 644 icon-beautyline.png %{buildroot}%{_hicolordir}/256x256/apps/%{app_id}.png
install -m 644 %{name}.desktop %{buildroot}%{_appsdir}/%{app_id}.desktop

%check
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
ldd %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_hicolordir}/256x256/apps/%{app_id}.png

%changelog
* Tue Dec 29 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.8-1
- Keyboard shortcuts can now be customized. See [KEYBOARD_SHORTCUTS.md](https://github.com/hkdb/aerion/blob/main/docs/KEYBOARD_SHORTCUTS.md) - [#373](https://github.com/hkdb/aerion/issues/373)
- Added a command launcher (`Ctrl+Shift+P`): jump to accounts and folders, open Settings, and search every folder of every account from one box, locally or on the server - related to #245
- Added System Balanced, Adwaita, Breeze, Yaru and Solarized themes - [#279](https://github.com/hkdb/aerion/issues/279)
- Added Solarized Light and Dark themes - [#279](https://github.com/hkdb/aerion/issues/279)
- Added System (Custom) theme that switches between the user specified light & dark theme based on OS preference - [#284](https://github.com/hkdb/aerion/issues/284)
- Detached composers now follow theme preview and switch in runtime
- Open detached composers are now shutdown aware and prompts the user to choose between discard, save, or keep editing
- Added custom themes: See [THEMES.md](https://github.com/hkdb/aerion/blob/main/docs/THEMES.md) - [#342](https://github.com/hkdb/aerion/issues/342) [#376](https://github.com/hkdb/aerion/issues/376)
- Outgoing Message-IDs now use the sender's domain instead of "`@aerion`" - [#487](https://github.com/hkdb/aerion/issues/487)
- Added Spanish (es) translation - @GonzaloRiera
- ... (see upstream for full release notes)

* Fri Dec 18 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.7-1
- Hovering a sender or recipient in the message header now shows their email address
- Added Spanish, Polish and Brazilian Portuguese spell-check dictionaries - [#535](https://github.com/hkdb/aerion/issues/535), [#504](https://github.com/hkdb/aerion/issues/504), [#523](https://github.com/hkdb/aerion/issues/523)
- Pane borders now flash only on keyboard navigation, not when a pane is clicked
- Fixed attachment filenames being able to escape the chosen folder on "Save all" - @PineappleEmperor & @satyakommula96 - 1
- Fixed attachments going missing or duplicating after a sync - [#482](https://github.com/hkdb/aerion/issues/482)
- Fixed quoted-printable attachments being corrupted on save, open and inline display - [#485](https://github.com/hkdb/aerion/issues/485)
- Fixed background sync re-fetching empty calendar messages in a loop until the app froze - [#524](https://github.com/hkdb/aerion/issues/524)
- S/MIME signatures are now validated against system trust roots, and only trusted signer certificates are cached - @PineappleEmperor & @satyakommula96 - 2
- Accepted server certificates are now trusted only for the account's mail servers, not globally - @PineappleEmperor & @satyakommula96 - 3
- Fixed SMTP STARTTLS fallback logic - @PineappleEmperor & @satyakommula96 - 4
- ... (see upstream for full release notes)

* Wed Nov 04 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.6-1
- Added Brazilian Portuguese (pt-BR) translation - @sasnascimento
- Added Japanse(ja) translation - @theluckystrike
- Added Turkish (tr) translation - @omertahaoztop
- Sync rework - [docs/SYNC_REWORK.md](docs/SYNC_REWORK.md)
- Improved debug/logging
- Fixed login by sending IMAP ID to servers that require it - [#457](https://github.com/hkdb/aerion/issues/457)
- "Mark all as read/unread" on a folder can now include mail older than the sync period (asks when there is any) - [#458](https://github.com/hkdb/aerion/issues/458)
- Empty folders now say when there are messages older than the sync period
- Gmail accounts archive to All Mail by default - [#464](https://github.com/hkdb/aerion/issues/464)
- Fixed shutdown/reboot when Aerion running in the background (SIGTERM now quits) - [#460](https://github.com/hkdb/aerion/issues/460)
- ... (see upstream for full release notes)

* Tue Sep 22 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.5-1
- Temp fix for launch crash caused by WebKitGTK 2.54.0 in latest runtime - [#431](https://github.com/hkdb/aerion/issues/431)
- Bumped wails to 2.16.0
- Bumped golang.org/x/image v0.41.0
- Bumped golang.org/x/net v0.56.0
- Bumped golang.org/x/sys v0.46.0
- Bumped golang.org/x/text v0.39.0

* Sat Sep 19 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.3.4-1
- Added default CC
- Added default BCC - [#341](https://github.com/hkdb/aerion/issues/341)
- Added default reply-to - [#404](https://github.com/hkdb/aerion/issues/404)
- Added merge identical messages in thread - [#222](https://github.com/hkdb/aerion/issues/222)
- Relabeled spellcheck dictionary English to English (US)
- Added spellcheck dictionary: English (UK) - [#417](https://github.com/hkdb/aerion/issues/417)
- Added spellcheck dictionary: Dutch
- Added dot and glow dot optional accents for unread messages
- Added window size persistence - [#217](https://github.com/hkdb/aerion/issues/217)
- Added mini calendar for easier navigation - [#368](https://github.com/hkdb/aerion/issues/368)
- ... (see upstream for full release notes)

* Fri Aug 07 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.3.3-1
- Message list redesign - [#70](https://github.com/hkdb/aerion/issues/70) + [#340](https://github.com/hkdb/aerion/issues/340)
- Added swipe gestures - right select and left delete - [#68](https://github.com/hkdb/aerion/issues/68)
- Added manual config of IMAP/SMTP auth mech
- Added digest auth for contacts and calendars - [#313](https://github.com/hkdb/aerion/issues/313)
- Added Polish translation - PR [#374](https://github.com/hkdb/aerion/pull/374)
- Fixed IMAP/SMTP auto auth mech - [#365](https://github.com/hkdb/aerion/issues/355)
- Fixed glitch when rapid deleting messages
- Refactored to engine-level serialization
- Improved toast notification logic - [#115](https://github.com/hkdb/aerion/issues/115)
- Added states to fix unwanted message list reset - [#348](https://github.com/hkdb/aerion/issues/348)
- ... (see upstream for full release notes)

* Fri Jul 17 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.3.2-1
- Added Spellcheck for languages using Latin alphabet - [#277](https://github.com/hkdb/aerion/issues/277)
- Improved profile pic support - [#183](https://github.com/hkdb/issues/183) - Requires force resync of contacts
- Added re-auth button to contact write
- Improved unread count and IDLE sync - [#327](https://github.com/hkdb/aerion/issues/327)
- True fix for duplicate e-mail add error - [#318](https://github.com/hkdb/aerion/issues/318)
- Fixed calendar auth on add - [#337](https://github.com/hkdb/aerion/issues/337)
- Added guard against wails bridge saturation dervied from calendar rapid view switch
- Fixed CarDAV sync profile pic bug - May require a force resync of contacts
- Fixed toast cutoff in mobile layout - [#339](https://github.com/hkdb/aerion/issues/339)
- Updated i18n translation

* Thu Jul 09 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.3.1-1
- Added custom oauth for imap, cardav, and caldav (designed for and tested with [Stalwart](https://stalw.art))
- Custom oauth refresh token handling fix
- Use TOFU cert store for DAV certs
- Added Google meet link support
- Timezone config fix
- Multi-day week and day view fix
- Multi-day monthly view fix - [#304](https://github.com/hkdb/aerion/issues/304)
- Composer body config - [#216](https://github.com/hkdb/aerion/issues/216)
- Attachment parsing improvements - [#307](https://github.com/hkdb/aerion/issues/307)
- Fixed eplying with correct identity [#325](https://github.com/hkdb/aerion/issues/325)
- ... (see upstream for full release notes)

* Tue Jun 23 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.3.0-1
- Prepared CardDav infra for extensibility
- Added Extension infrastructure
- ALPHA: Added Contacts extension - shipped disabled
- ALPHA: Added Calendar extension - shipped disabled - [#28](https://github.com/hkdb/aerion/issues/28)
- Updated extension translations:
- Czech
- French
- German
- Italian
- Vietnamese
- ... (see upstream for full release notes)

* Wed May 27 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.2.5-1
- Sync progress indication redesign and shifting folder tree fix - [#204](https://github.com/hkdb/aerion/issues/204)
- Added German translation - PR [#194](https://github.com/hkdb/aerion/pull/194)
- Added Italian translation - PR [#208](https://github.com/hkdb/aerion/pull/208)
- Dark content auto bg color and overrides - [#195](https://github.com/hkdb/aerion/issues/195)
- Added guard rails to prevent accidental close of dialogs - [#201](https://github.com/hkdb/aerion/issues/201) - [#198](https://github.com/hkdb/aerion/issues/198)
- Fixed message list on folder switch bug - [#200](https://github.com/hkdb/aerion/issues/200)
- Fixed detached composer draft ops - [#213](https://github.com/hkdb/aerion/issues/213) - [#214](https://github.com/hkdb/aerion/issues/214)
- Fixed send receipt feature
- Fixed dark themes composer lists - [#215](https://github.com/hkdb/aerion/issues/215)
- Fixed setting dialog layout - [#203](https://github.com/hkdb/aerion/issues/203)
- ... (see upstream for full release notes)

* Wed May 20 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.2.4-1
- Improved oAuth browser open - [#120](https://github.com/hkdb/aerion/issues/120)
- Added copy link for oAuth - [#120](https://github.com/hkdb/aerion/issues/120)
- Added dark mail content option - [#49](https://github.com/hkdb/aerion/issues/49)
- Use desktop portal for email links first and fallback to xdg-open if it fails
- Added -version flag - [#167](https://github.com/hkdb/aerion/issues/167)
- Added setup exe and default app registration for Windows - [#149](https://github.com/hkdb/aerion/issues/149)
- Added Norwegian translation - [#150](https://github.com/hkdb/aerion/issues/150)
- Fixed dark to light core theme switch bug - [#187](https://github.com/hkdb/aerion/issues/187)

* Sat May 16 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v0.2.3-1
- Added Czech translation
- Added drag-and-drop to move messages to another folder
- Added cross account copy/move mail - [#108](https://github.com/hkdb/aerion/issues/108)
- Added draggable recipients in composer - [#111](https://github.com/hkdb/aerion/issues/111)
- Added auto-commit recipient on lost focus - [#85](https://github.com/hkdb/aerion/issues/85)
- Added composer del/backspace guard to prevent accidental message delete
- Fixed detached composer system theme detection - [#153](https://github.com/hkdb/aerion/issues/153)
- Fixed launch flow - [#154](https://github.com/hkdb/aerion/issues/154)
- Fixed dark theme rendering - [#155](https://github.com/hkdb/aerion/issues/155)
- Added unread count update after background sync to ensure accuracy

