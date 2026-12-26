
ARG FEDORA_VER=version

# Stage 1: DNF/rpmlint config & COPR repos
FROM fedora:${FEDORA_VER} AS base

ENV TERM="xterm-256color" \
    CCACHE_COMPILERCHECK=content \
    CCACHE_MAXSIZE=2G \
    CARGO_INCREMENTAL=0

RUN echo -e "color=always\nmax_parallel_downloads=10" >> /etc/dnf/dnf.conf && \
    mkdir -p /etc/xdg/rpmlint && \
    dnf copr enable -y infiniti151/flatpak-apps && \
    dnf copr enable -y infiniti151/rpmcrab && \
    cat > /etc/xdg/rpmlint/rpmcrab.toml <<'EOF'
Filters = [
"no-copyright-comment",
"patch-tag",
]
EOF

# Stage 2: Protected base dependencies
FROM base AS dependencies

RUN dnf upgrade -y && \
    dnf install -y \
        ccache \
        dnf-plugins-core \
        desktop-rpm-macros \
        glibc-langpack-en \
        npm \
        rpm-build \
        rpmdevtools \
        rpmcrab \
        sccache && \
    dnf clean all && \
    rm -rf /var/cache/dnf/*

# Stage 3: App-specific build dependencies (managed by scripts/update_dockerfile.py)
FROM dependencies AS builder

# --- APP_DEPS_START ---
RUN dnf install -y \
    # --- keymaker dependencies --- \
    'pkgconfig(gee-0.8)' \
    'pkgconfig(gio-2.0)' \
    'pkgconfig(glib-2.0)' \
    'pkgconfig(gtk4)' \
    'pkgconfig(json-glib-1.0)' \
    'pkgconfig(libadwaita-1)' \
    'pkgconfig(vte-2.91-gtk4)' \
    appstream \
    blueprint-compiler \
    desktop-file-utils \
    forge-srpm-macros \
    gcc \
    gettext \
    gtk-update-icon-cache \
    meson \
    valac && \
    dnf clean all && \
    rm -rf /var/cache/dnf/*
# --- APP_DEPS_END ---

WORKDIR /github/workspace
