%if 0%{?eln}
%global         debug_package       %{nil}
%endif
%global         app_id              io.github.nacho.teclas
%global         forgeurl            https://github.com/nacho/teclas
%global         tag                 v%{version}

Name:           teclas
Version:        3.2.0
Release:        1%{?dist}
Summary:        Learn touch typing
License:        GPL-3.0-or-later AND MIT AND Unicode-3.0
BugURL:         https://github.com/Infiniti151/flatpak-apps

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}

BuildRequires:  meson >= 0.59.0
BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  appstream
BuildRequires:  pkgconfig(gtk4) >= 4.18
BuildRequires:  pkgconfig(libadwaita-1) >= 1.7
BuildRequires:  pkgconfig(glib-2.0)

Requires:       hicolor-icon-theme

%description
Teclas is a modern typing tutor application that helps you learn and improve your touch typing skills through structured lessons. It provides a clean and intuitive interface for practicing typing.

Teclas es una aplicación moderna para aprender mecanografía que te ayuda a aprender y mejorar tus habilidades de escritura táctil. Proporciona una interfaz limpia e intuitiva para practicar mecanografía.

Teclas est une application moderne d'apprentissage de la dactylographie qui vous aide à apprendre et améliorer vos compétences de frappe au toucher. Elle offre une interface claire et intuitive pour pratiquer la dactylographie.

Teclas é unha aplicación moderna para aprender mecanografía que che axuda a aprender e mellorar as túas habilidades de escritura táctil. Proporciona unha interface limpa e intuitiva para practicar mecanografía.

Teclas è un'applicazione moderna per imparare a digitare che ti aiuta ad apprendere e migliorare le tue abilità di dattilografia. Fornisce un'interfaccia pulita e intuitiva per esercitarsi nella digitazione.

Teclas to nowoczesna aplikacja do nauki pisania, która pomaga nauczyć się i poprawić umiejętności pisania bezwzrokowego. Zapewnia przejrzysty i intuicyjny interfejs do ćwiczenia pisania.

Teclas é uma aplicação moderna de aprendizagem de mecanografia que o ajuda a aprender e melhorar as suas capacidades de escrita táctil. Fornece uma interface limpa e intuitiva para praticar mecanografia.

Features include structured lessons, keyboard layout visualization, and progress tracking to help you become a more efficient typist.

Lessons and keyboard layouts are available for US English, Spanish, German, French, Galician, Italian, Polish, Portuguese, and Brazilian Portuguese. Other system layouts fall back to US English.

Las características incluyen lecciones estructuradas, visualización del diseño del teclado y seguimiento del progreso para ayudarte a convertirte en un mecanógrafo más eficiente.

Les fonctionnalités incluent des leçons structurées, la visualisation de la disposition du clavier et le suivi des progrès pour vous aider à devenir un dactylographe plus efficace.

As características inclúen leccións estruturadas, visualización do deseño do teclado e seguimento do progreso para axudarche a converterte nun mecanógrafo máis eficiente.

Le funzionalità includono lezioni strutturate, visualizzazione del layout della tastiera e monitoraggio dei progressi per aiutarti a diventare un dattilografo più efficiente.

Funkcje obejmują uporządkowane lekcje, wizualizację układu klawiatury i śledzenie postępów, aby pomóc Ci stać się bardziej wydajnym maszynistą.

As funcionalidades incluem lições estruturadas, visualização do layout do teclado e acompanhamento do progresso para o ajudar a tornar-se um mecanógrafo mais eficiente.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build
env CARGO_HOME=.cargo cargo tree -e normal --prefix none --format '{p}: {l}' | sed -E 's/ \(\*\)$//; s/ \(\/[^)]*\)//' | sort -u > LICENSE.dependencies

%install
%meson_install
%find_lang %{name}

%check
%meson_test
desktop-file-validate %{buildroot}%{_appsdir}/%{app_id}.desktop
appstreamcli validate --no-net --explain %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
glib-compile-schemas --dry-run --strict %{buildroot}%{_gschemasdir}/

%files -f %{name}.lang
%license COPYING LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Tue Dec 15 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 3.2.0-1
- The text to type is shown in a single line, with the typed part highlighted
- A pending dead key is shown on the next letter, e.g. the accent of “ó” before typing the “o”
- Screen readers can read the text to type and announce the next key to press, including the dead key for accented letters, mistakes and clean runs
- The repetition counter now counts clean runs
- Clearer lesson page with a larger lesson title
- The Start Lesson button can be used with the keyboard
- The on-screen keyboard no longer overlaps its symbols with large text
- Replaced the main menu with an About button
- The About dialog and the course completion page show the Mundi and Keypunch icons
- The welcome pages use the default text size and show all their icons
- ... (see upstream for full release notes)

* Mon Dec 14 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 3.1.1-1
- Keyboard layouts that keep the US key positions, such as Italian (US) or German (US), now use the US keyboard and lessons
- Unsupported US-based layouts, such as Russian (US, phonetic), now show the unsupported layout banner
- Fixed the hand guide drawing outside its area
- Updated Italian translations
- Updated dependencies
