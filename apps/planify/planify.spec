%global         app_id              io.github.alainm23.planify
%global         forgeurl            https://github.com/alainm23/planify
%global         tag                 v%{version}

Name:           planify
Version:        4.22.1
Release:        1%{?dist}
Summary:        Forget about forgetting things
License:        GPL-3.0-or-later
BugURL:         https://github.com/Infiniti151/flatpak-apps/issues

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson
BuildRequires:  vala
BuildRequires:  valadoc
BuildRequires:  gcc
BuildRequires:  desktop-file-utils
BuildRequires:  appstream
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  python3
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  pkgconfig(chrono)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0) >= 2.70
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(goa-1.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(sqlite3)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.7.0
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libical-glib)
BuildRequires:  pkgconfig(libsecret-1)
BuildRequires:  pkgconfig(libspelling-1)
BuildRequires:  pkgconfig(gtksourceview-5)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(libportal)
BuildRequires:  pkgconfig(libportal-gtk4)
BuildRequires:  pkgconfig(libecal-2.0) >= 3.45.1
BuildRequires:  pkgconfig(libedataserver-1.2) >= 3.45.1

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       hicolor-icon-theme

%description
Planify is your modern and powerful task manager that helps you keep your life organized. With a clean and intuitive interface, cloud synchronization, and advanced features, you'll never forget what matters again.

Core Features:
- Modern and clean interface designed with GTK4 and libadwaita
- Drag and drop to organize tasks and projects effortlessly
- Visual progress indicators for each project
- Smart organization with sections and custom labels
- Calendar integration to visualize your schedule
- Multiple reminders per task to never miss a deadline
- Dark mode with seamless system theme integration
- Quick and powerful search to find anything instantly
- Recurring tasks with flexible patterns
- Attachments and links in your tasks

Cloud Synchronization:
- Full synchronization with Todoist to access your tasks from anywhere
- Support for Nextcloud and CalDAV servers (Radicale, Baïkal) to keep your data private
- Offline mode: work without internet and sync when you're back online
- Cross-platform synchronization to access from any device

* Planify is not created by, affiliated with, or supported by Doist

%package        libs
Summary:        Shared libraries for %{name}

%description    libs
The %{name}-libs package contains the shared libraries used by applications
built around the Planify ecosystem.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries, header files, and Vala bindings
for developing applications that use Planify's core API.

%prep
%forgesetup

# chrono is packaged separately (libchrono); never fall back to a bundled copy
rm -f subprojects/chrono.wrap

if [ -f scripts/update-translations.py ]; then
    python3 scripts/update-translations.py
fi

%conf
%meson \
    -Dprofile=default \
    -Dportal=true \
    -Devolution=true \
    -Dgoa=true \
    -Dspelling=enabled \
    -Dmanpage=false

%build
%meson_build

%install
%meson_install
%find_lang %{app_id}

rm -f %{buildroot}%{_scalableiconsdir}/%{app_id}.Devel.svg

%check
%meson_test --suite cli
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files -f %{app_id}.lang
%license LICENSE
%doc README.md
%{_bindir}/%{app_id}*
%{_libexecdir}/%{app_id}-search-provider
%{_appsdir}/%{app_id}.desktop
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_dbusservicesdir}/{%{app_id}.service,%{app_id}.SearchProvider.service}
%{_searchprovidersdir}/%{app_id}.SearchProvider.ini

%files libs
%{_libdir}/libplanify.so.*

%files devel
%{_includedir}/%{name}/
%{_libdir}/libplanify.so
%{_libdir}/pkgconfig/%{name}.pc
%{_datadir}/vala/vapi/%{name}.*

%changelog
* Sat Dec 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.22.1-1
- Planify 4.22.1 fixes several Todoist sync issues, speeds up sorting tasks by name and keeps the window usable with large text.
- Sorting tasks by name is much faster. With 10,000 tasks it went from about 530 ms to 13 ms.
- The window keeps its minimum width when using large text or a bigger font size.
- The main menu, tooltips and keyboard shortcuts follow the GNOME conventions more closely. Ctrl+? opens the keyboard shortcuts.
- Todoist: tasks added offline in a new section no longer show up twice after syncing.
- Todoist: open sections no longer fold themselves on sync.
- Todoist: deleted projects no longer come back without a name until the next restart.
- Reminders saved in the database are no longer registered twice.
- CalDAV: picking only a date for an imported deadline now keeps it as a date, without a time.
- Fixed an overflow in the preferences.

* Thu Dec 24 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.22.0-1
- Planify 4.22.0 lets you open views in their own windows, adds many keyboard shortcuts, redesigns the sidebar filters, the preferences and the change history, and syncs deadlines with CalDAV and Nextcloud.
- Merry Christmas and happy holidays to everyone who uses and supports Planify! 🎄
- Today, Scheduled, filters, labels and projects can be opened in their own window. Ctrl+W closes them.
- New keyboard shortcuts: Ctrl+A selects all tasks in a project, Shift+click selects a range, Ctrl+Z undoes deleting a task, Alt+Up and Alt+Down move the focused task, and the arrow keys move between tasks.
- Moving a task lets you pick a section of the destination project, also with several tasks selected.
- Projects, labels and sections can use any custom color, except on Todoist.
- Deadlines on CalDAV and Nextcloud tasks now sync with the server.
- Tasks added or edited with planify-cli are sent to the server and show up in the open window right away.
- Quick Add removes a detected date from the task title, so "Buy milk tomorrow" becomes "Buy milk", and now recognizes weekdays such as "next monday at 3pm".
- New "Remove Unused Labels" action in the Labels view.
- ... (see upstream for full release notes)

* Tue Dec 08 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.21.3-1
- Planify 4.21.3 fixes data loss when restoring a backup, a crash after deleting all data, and reminders that didn't show up after the computer woke up.
- New Features:
- Labels can now be excluded in Filter by Labels: right-click a label to hide the tasks that have it.
- Duplicated tasks are placed according to the "New task position" setting and briefly highlighted.
- Planify restarts by itself after deleting all data.
- Detected dates and priorities in the new task dialog now land on their button, and the date button reacts when a date arrives.
- Fixes:
- Fixed restoring a backup mixing the restored data with the existing data, which could lose or duplicate projects and tasks.
- Fixed a crash when deleting all data, especially with "Run in background" turned on, and the window sometimes staying hidden afterwards.
- Fixed reminders that came due while the computer was asleep only appearing after opening Planify.
- ... (see upstream for full release notes)

* Sat Dec 05 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.21.2-1
- Planify 4.21.2 fixes reminders on recurring Todoist tasks and project creation on some CalDAV servers.
- Fixed reminders on Todoist tasks firing again after a sync, and "Complete" in a reminder notification skipping occurrences of a recurring task.
- Fixed relative Todoist reminders (for example 30 minutes before) ignoring their offset.
- "Complete" in a notification now also completes the task in Todoist or CalDAV.
- Fixed creating a project on CalDAV servers whose address has no trailing slash, such as Vikunja. When the server doesn't allow creating projects, an error is shown and no tasks are lost.
- Moving a task to another CalDAV list now shows a clear error when the server rejects it, instead of copying and deleting the task.
- Fixed the loading animation getting stuck after some CalDAV syncs.
- New Nextcloud logo in the account setup page.

* Tue Dec 01 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.21.1-1
- Planify 4.21.1 fixes a crash when closing the new task dialog.
- Fixed a crash when closing the new task dialog, after saving or cancelling a task or subtask, in accounts that have labels (for example Nextcloud).
- Fixed a similar problem after deleting a reminder in the new task dialog.
- Removed a warning shown at startup for the local account.

* Thu Nov 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.21.0-1
- Planify 4.21.0 brings offline support for CalDAV, Nextcloud and Nextcloud Deck, a more reliable Todoist sync, client certificates (mTLS), attachments that keep working after the original file moves, and many fixes and memory improvements.
- New Features:
- Added offline support for CalDAV and Nextcloud: tasks, sections and calendars can be created, edited, completed, moved and deleted without a connection, and are sent on the next sync.
- Added offline support for Nextcloud Deck: cards, stacks and boards work without a connection, including moving cards between boards.
- Added client certificate (mTLS) authentication for CalDAV and Nextcloud, with .pem and .p12/.pfx files.
- Attachments are now copied into Planify's data folder, so they keep opening after the original file is moved or deleted. Files can also be attached while creating a task.
- Added dragging tasks in All Tasks onto sidebar lists and onto other tasks to make them subtasks.
- Added sort and filter options to the Label view.
- Added sorting by deadline in projects, Today, Scheduled, filters and labels.
- Added setting a deadline on multiple selected tasks.
- ... (see upstream for full release notes)

* Thu Nov 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.20.0-1
- Planify 4.20.0 is a big release with Nextcloud Deck integration, CalDAV reminder sync, productivity goals, GNOME Online Accounts detection, and many features, fixes and performance improvements. Update now and enjoy a smoother experience.
- New Features:
- Added Nextcloud Deck integration — boards, stacks and cards sync two-way as projects, sections and tasks, with labels, archive, drag and drop between stacks and boards, and order preservation.
- Added a productivity goals system — daily and weekly targets (fixed or dynamic), a mini progress widget in the app menu, and an 8-week activity heatmap in the productivity report.
- Added "Repeat from completion date" — recurring tasks can repeat from the day they are completed instead of their due date, per task, matching how apps like Tasks.org behave (local and Todoist).
- Added detection and import of CalDAV accounts from GNOME Online Accounts — a subtle link under the account list imports Nextcloud/ownCloud (via Login Flow v2) or generic CalDAV accounts with the server URL prefilled.
- Added a completed tasks section to the Today view, toggleable from the view settings.
- Added a project filter to the Completed view and sort/filter controls to the All Tasks view, matching the project views.
- Added All Tasks and Labels as Home View options in Preferences.
- Added a calendar sources preferences page to choose which calendars are shown.
- ... (see upstream for full release notes)

* Thu Nov 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.20.0-1
- Planify 4.20.0 is a big release with Nextcloud Deck integration, CalDAV reminder sync, productivity goals, GNOME Online Accounts detection, and many features, fixes and performance improvements. Update now and enjoy a smoother experience.
- New Features:
- Added Nextcloud Deck integration — boards, stacks and cards sync two-way as projects, sections and tasks, with labels, archive, drag and drop between stacks and boards, and order preservation.
- Added a productivity goals system — daily and weekly targets (fixed or dynamic), a mini progress widget in the app menu, and an 8-week activity heatmap in the productivity report.
- Added "Repeat from completion date" — recurring tasks can repeat from the day they are completed instead of their due date, per task, matching how apps like Tasks.org behave (local and Todoist).
- Added detection and import of CalDAV accounts from GNOME Online Accounts — a subtle link under the account list imports Nextcloud/ownCloud (via Login Flow v2) or generic CalDAV accounts with the server URL prefilled.
- Added a completed tasks section to the Today view, toggleable from the view settings.
- Added a project filter to the Completed view and sort/filter controls to the All Tasks view, matching the project views.
- Added All Tasks and Labels as Home View options in Preferences.
- Added a calendar sources preferences page to choose which calendars are shown.
- ... (see upstream for full release notes)

* Thu Nov 26 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.21.0-1
- Planify 4.21.0 brings offline support for CalDAV, Nextcloud and Nextcloud Deck, a more reliable Todoist sync, client certificates (mTLS), attachments that keep working after the original file moves, and many fixes and memory improvements.
- New Features:
- Added offline support for CalDAV and Nextcloud: tasks, sections and calendars can be created, edited, completed, moved and deleted without a connection, and are sent on the next sync.
- Added offline support for Nextcloud Deck: cards, stacks and boards work without a connection, including moving cards between boards.
- Added client certificate (mTLS) authentication for CalDAV and Nextcloud, with .pem and .p12/.pfx files.
- Attachments are now copied into Planify's data folder, so they keep opening after the original file is moved or deleted. Files can also be attached while creating a task.
- Added dragging tasks in All Tasks onto sidebar lists and onto other tasks to make them subtasks.
- Added sort and filter options to the Label view.
- Added sorting by deadline in projects, Today, Scheduled, filters and labels.
- Added setting a deadline on multiple selected tasks.
- ... (see upstream for full release notes)

* Sat Sep 12 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.20.0-1
- Planify 4.20.0 is a big release with Nextcloud Deck integration, CalDAV reminder sync, productivity goals, GNOME Online Accounts detection, and many features, fixes and performance improvements. Update now and enjoy a smoother experience.
- New Features:
- Added Nextcloud Deck integration — boards, stacks and cards sync two-way as projects, sections and tasks, with labels, archive, drag and drop between stacks and boards, and order preservation.
- Added a productivity goals system — daily and weekly targets (fixed or dynamic), a mini progress widget in the app menu, and an 8-week activity heatmap in the productivity report.
- Added "Repeat from completion date" — recurring tasks can repeat from the day they are completed instead of their due date, per task, matching how apps like Tasks.org behave (local and Todoist).
- Added detection and import of CalDAV accounts from GNOME Online Accounts — a subtle link under the account list imports Nextcloud/ownCloud (via Login Flow v2) or generic CalDAV accounts with the server URL prefilled.
- Added a completed tasks section to the Today view, toggleable from the view settings.
- Added a project filter to the Completed view and sort/filter controls to the All Tasks view, matching the project views.
- Added All Tasks and Labels as Home View options in Preferences.
- Added a calendar sources preferences page to choose which calendars are shown.
- ... (see upstream for full release notes)

* Thu Sep 03 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.19.5-1
- Planify 4.19.5 is a maintenance release focused on bug fixes, reliability improvements, and new features.
- Bug Fixes:
- Fixed missed automatic backup on startup — if Planify was closed at midnight, the scheduled backup was silently skipped. Now, if automatic backup is enabled and no backup has run today, one is triggered immediately on startup.
- Fixed completing a recurring task from a notification — it was marking the task as fully completed instead of advancing to the next occurrence. Now correctly calls update_next_recurrency() as the UI does.
- Fixed keyboard navigation UX — Tab in EditableTextView now moves focus to the next widget instead of inserting spaces, and pressing Enter on a focused checkbox now completes the task.
- Fixed attachment file_size integer overflow — file_size is now treated as a string throughout, preventing unhandled overflow errors for values ≥ 2^63.
- Fixed drag and drop reliability and visual feedback in ReorderChild — softer background, subtle border, and rounder corners using the accent color.
- Fixed CalDAV related-to parsing — uses the already known related-id from libical and checks the reltype param to determine if a task is a parent.
- Fixed reading X-PINNED and X-APPLE-SORT-ORDER from CalDAV — replaced ICal.PropertyKind.from_string() with iteration over X_PROPERTY kind and matching by get_x_name(), fixing pin status and sort order persistence with Radicale and other servers.
- New Features:
- ... (see upstream for full release notes)

* Wed Sep 02 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 4.18.0-1
- Refactored Quick Find to use ListView, significantly improving search performance with large result sets, thanks to @byquanton.
- Improved task rendering performance by lazily loading task details and batching ItemRow creation,reducing UI overhead and improving responsiveness, thanks to @byquanton.
- Fixed a crash when typing dates with years below 1000 in the due date picker, thanks to @pgrit.
- Optimized database operations by batching inserts when importing projects and batching deletes when removing them, improving overall performance, thanks to @byquanton.
- Fixed Quick Find getting stuck in multi-select mode by improving Ctrl key detection during mouse events, thanks to @pgrit.
- Added support for Todoist assignment filtering in the Today view, allowing filtering by assigned and unassigned tasks, thanks to @alyraffauf.
- Added a mandatory Todoist API migration flow with a warning and re-login option to ensure continued sync support, thanks to @alainm23.
- Improved Radicale CalDAV compatibility by accepting HTTP 201 responses for PUT requests, fixing sync issues when updating tasks, thanks to @mntmn.
- Fixed filtering by labels in Today and other non-project views, thanks to @byquanton.
- Fixed manual task ordering synchronization with CalDAV and Nextcloud, ensuring consistent ordering after drag and drop actions, thanks to @pgrit.
- ... (see upstream for full release notes)

* Sat Jul 18 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v4.19.5-1
- Planify 4.19.5 is a maintenance release focused on bug fixes, reliability improvements, and new features.
- Bug Fixes:
- Fixed missed automatic backup on startup — if Planify was closed at midnight, the scheduled backup was silently skipped. Now, if automatic backup is enabled and no backup has run today, one is triggered immediately on startup.
- Fixed completing a recurring task from a notification — it was marking the task as fully completed instead of advancing to the next occurrence. Now correctly calls update_next_recurrency() as the UI does.
- Fixed keyboard navigation UX — Tab in EditableTextView now moves focus to the next widget instead of inserting spaces, and pressing Enter on a focused checkbox now completes the task.
- Fixed attachment file_size integer overflow — file_size is now treated as a string throughout, preventing unhandled overflow errors for values ≥ 2^63.
- Fixed drag and drop reliability and visual feedback in ReorderChild — softer background, subtle border, and rounder corners using the accent color.
- Fixed CalDAV related-to parsing — uses the already known related-id from libical and checks the reltype param to determine if a task is a parent.
- Fixed reading X-PINNED and X-APPLE-SORT-ORDER from CalDAV — replaced ICal.PropertyKind.from_string() with iteration over X_PROPERTY kind and matching by get_x_name(), fixing pin status and sort order persistence with Radicale and other servers.
- New Features:
- ... (see upstream for full release notes)

* Thu Jun 04 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - v4.19.4-1
- Planify 4.19.4 is a maintenance release focused on bug fixes.
- Bug Fixes:
- Fixed a crash when updating a task with no priority set on Mailbox.org and Open-Xchange servers.
- Fixed completed tasks generating an ambiguous local timestamp in the VTODO — now uses UTC with the Z suffix, fixing sync errors with DAVx5 on Android.
- Fixed inconsistent accent colors across the app — accent color logic is now centralized and correctly follows the system accent color setting.

