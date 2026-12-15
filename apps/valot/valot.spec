%global         app_id        com.odnoyko.valot
%global         forgeurl      https://gitlab.com/valot/app/valot
%global         tag           v%{version}

Name:           valot
Version:        0.9.4
Release:        1%{?dist}
Summary:        Time tracking without the hassle
License:        MIT
BugURL:         https://github.com/Infiniti151/flatpak-apps

BuildArch:      noarch

%forgemeta

URL:            %{forgeurl}
Source0:        %{forgesource}
Patch0:         https://raw.githubusercontent.com/Infiniti151/flatpak-apps/main/apps/valot/rpm-private-icons.patch

BuildRequires:  meson >= 1.0.0
BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  desktop-rpm-macros
BuildRequires:  forge-srpm-macros
BuildRequires:  gettext
BuildRequires:  gjs
BuildRequires:  glibc-langpack-en
BuildRequires:  gtk-update-icon-cache
BuildRequires:  pkgconfig(glib-2.0)

Requires:       gtk4
Requires:       gjs
Requires:       hicolor-icon-theme
Requires:       libadwaita
Requires:       libgda
Requires:       libgda-sqlite
Requires:       libsoup3
Requires:       webkitgtk6.0

%description
Valot combines time tracking with earnings calculation in one clean app. Set your hourly rates, track your work time, and instantly see what you've earned. Simple tracking for professionals who value their time.

Valot kombiniert Zeiterfassung mit Einkommensberechnung in einer übersichtlichen App. Legen Sie Ihre Stundensätze fest, verfolgen Sie Ihre Arbeitszeit und sehen Sie sofort, was Sie verdient haben. Einfache Erfassung für Profis, die ihre Zeit schätzen.

Valot combina il monitoraggio del tempo con il calcolo dei guadagni in un'app pulita. Imposta le tue tariffe orarie, monitora il tuo tempo di lavoro e vedi istantaneamente quanto hai guadagnato. Monitoraggio semplice per professionisti che apprezzano il loro tempo.

Valot объединяет учёт времени и расчёт заработка в одном удобном приложении. Устанавливайте почасовые ставки, отслеживайте рабочее время и мгновенно видите свой заработок. Простой учёт для профессионалов, которые ценят своё время.

Valot поєднує облік часу та розрахунок заробітку в одному зручному застосунку. Встановлюйте погодинні ставки, відстежуйте робочий час та миттєво бачте свій заробіток. Простий облік для професіоналів, які цінують свій час.

Key Features:

Hauptfunktionen:

Caratteristiche principali:

Основные возможности:

Основні можливості:
- Compact tracker accessible via system hotkeys for quick time logging
- Kompakter Tracker über System-Tastenkombinationen für schnelle Zeiterfassung
- Tracker compatto accessibile tramite scorciatoie di sistema per una rapida registrazione del tempo
- Компактный трекер, доступный через системные горячие клавиши для быстрого учёта времени
- Компактний трекер, доступний через системні гарячі клавіші для швидкого обліку часу
- Real-time task tracking with live timer updates and instant feedback
- Echtzeit-Aufgabenverfolgung mit Live-Timer-Updates und sofortigem Feedback
- Monitoraggio delle attività in tempo reale con aggiornamenti del timer dal vivo e feedback istantaneo
- Отслеживание задач в реальном времени с обновлениями таймера и мгновенной обратной связью
- Відстеження завдань у реальному часі з оновленнями таймера та миттєвим зворотним зв'язком
- Project organization with custom colors and icons for easy identification
- Projektorganisation mit benutzerdefinierten Farben und Symbolen zur einfachen Identifizierung
- Organizzazione dei progetti con colori e icone personalizzati per una facile identificazione
- Организация проектов с пользовательскими цветами и значками для лёгкой идентификации
- Організація проектів із власними кольорами та значками для легкої ідентифікації
- Client management with custom currency support for international work
- Kundenverwaltung mit benutzerdefinierter Währungsunterstützung für internationale Arbeit
- Gestione clienti con supporto valuta personalizzato per lavoro internazionale
- Управление клиентами с поддержкой пользовательских валют для международной работы
- Керування клієнтами з підтримкою власних валют для міжнародної роботи
- Comprehensive reporting with detailed charts and statistics
- Umfassende Berichte mit detaillierten Diagrammen und Statistiken
- Reportistica completa con grafici dettagliati e statistiche
- Комплексные отчёты с подробными графиками и статистикой
- Комплексні звіти з детальними графіками та статистикою
- HTML/PDF export capabilities with professional formatting options
- HTML/PDF-Exportfunktionen mit professionellen Formatierungsoptionen
- Capacità di esportazione HTML/PDF con opzioni di formattazione professionale
- Возможности экспорта HTML/PDF с профессиональными опциями форматирования
- Можливості експорту HTML/PDF з професійними опціями форматування
- Built-in Pomodoro timer with customizable session lengths for focused work
- Integrierter Pomodoro-Timer mit anpassbaren Sitzungslängen für fokussiertes Arbeiten
- Timer Pomodoro integrato con durate di sessione personalizzabili per lavoro concentrato
- Встроенный таймер Pomodoro с настраиваемой длительностью сеансов для сосредоточенной работы
- Вбудований таймер Pomodoro з налаштовуваною тривалістю сеансів для зосередженої роботи
- Clear and intuitive interface designed for effortless daily use
- Klare und intuitive Oberfläche für mühelosen täglichen Gebrauch
- Interfaccia chiara e intuitiva progettata per un uso quotidiano senza sforzo
- Чистый и интуитивный интерфейс для лёгкого ежедневного использования
- Чистий та інтуїтивний інтерфейс для легкого щоденного використання

Valot offers a clean, modern interface, making time tracking simple and efficient without getting in your way.

Valot bietet eine klare, moderne Oberfläche und macht die Zeiterfassung einfach und effizient, ohne Ihnen im Weg zu stehen.

Valot offre un'interfaccia pulita e moderna, rendendo il monitoraggio del tempo semplice ed efficiente senza intralciarti.

Valot предлагает чистый современный интерфейс, делая учёт времени простым и эффективным, не мешая вашей работе.

Valot пропонує чистий сучасний інтерфейс, роблячи облік часу простим та ефективним, не заважаючи вашій роботі.

%prep
%forgeautosetup -p1

%conf
%meson

%build
%meson_build

%install
%meson_install
%find_lang %{name}

%check
%meson_test

%files -f %{name}.lang
%license COPYING LICENSE
%doc CHANGELOG.md README.md
%{_bindir}/%{app_id}
%{_datadir}/{%{name},%{app_id}}
%{_appsdir}/%{app_id}.desktop
%{_scalableiconsdir}/%{app_id}.svg
%{_symboliciconsdir}/%{app_id}-symbolic.svg
%{_gschemasdir}/%{app_id}.gschema.xml
%{_dbusservicesdir}/%{app_id}.service
%{_metainfodir}/%{app_id}.metainfo.xml

%changelog
* Tue Dec 15 2026 Infiniti151 <43163551+Infiniti151@users.noreply.github.com> - 0.9.4-1
- Bug Fixes
- Plugin system update
- Fixed translation files by Alex White
- Created Pango Markup Utility to avoid bug with empty names in Tasks.
- CSV Import / Export
- New Database Schema
- Update base for Synch Plugins
- Base for Tag system implemented
- Base for Theme Customisation implemented
- Changes in basic app layout
