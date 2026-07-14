Name:           pygitmerge
Version:        %{_version}
Release:        1%{?dist}
Summary:        Professional Git client with advanced 3-way merge editor
License:        MIT
URL:            https://github.com/andreasfreyer/GITclient
BuildArch:      noarch

Source0:        pygitmerge-%{_version}.tar.gz

Requires:       python3 >= 3.10
Requires:       python3-pygit2
Requires:       python3-pyqt6
Requires:       python3-qscintilla-qt6
Requires:       python3-pyqtgraph
Requires:       python3-diff-match-patch
Requires:       python3-PyYAML
Requires:       python3-pydantic
Requires:       python3-dateutil
Requires:       python3-click
Requires:       python3-markdown
Requires:       python3-pygments
Requires:       python3-keyring
Requires:       git

%description
PyGitMerge is a professional Git client built with PyQt6, featuring
a powerful 3-way merge editor with WinMerge-style synchronized line
numbers using phantom lines.

Key features:
- Visual 3-way merge editor with synchronized phantom lines
- Interactive visual rebase with drag-and-drop commit reordering
- Branch management with checkout, merge, and rebase operations
- File-level stash operations for selective changes
- Conflict resolution with inline editing
- Five themes: System, Light, Warm Light, Dark, Midnight
- Syntax highlighting for 100+ languages
- Built-in help system for Git beginners

%prep
# Extract the source tarball that build-rpm.sh placed under SOURCES/.
# Without this step rpmbuild has no working tree and %install can't find
# the pygitmerge/ and assets/ directories.
%setup -q -n pygitmerge-%{_version}

%install
# Application files
mkdir -p %{buildroot}/opt/pygitmerge
cp -a pygitmerge %{buildroot}/opt/pygitmerge/
cp -a assets %{buildroot}/opt/pygitmerge/
cp packaging/pygitmerge.sh %{buildroot}/opt/pygitmerge/
chmod 755 %{buildroot}/opt/pygitmerge/pygitmerge.sh

# Version file
echo "%{_version}" > %{buildroot}/opt/pygitmerge/pygitmerge/_version.txt

# User documentation
if [ -d docs/user ]; then
    mkdir -p %{buildroot}/opt/pygitmerge/docs
    cp -a docs/user %{buildroot}/opt/pygitmerge/docs/
fi

# Launcher symlink
mkdir -p %{buildroot}/usr/bin
ln -sf /opt/pygitmerge/pygitmerge.sh %{buildroot}/usr/bin/pygitmerge

# Desktop entry
mkdir -p %{buildroot}/usr/share/applications
cp packaging/pygitmerge.desktop %{buildroot}/usr/share/applications/

# Icons
mkdir -p %{buildroot}/usr/share/icons/hicolor/scalable/apps
cp assets/icon.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/pygitmerge.svg
for size in 48 128 256; do
    mkdir -p %{buildroot}/usr/share/icons/hicolor/${size}x${size}/apps
    if [ -f assets/icon_${size}.png ]; then
        cp assets/icon_${size}.png %{buildroot}/usr/share/icons/hicolor/${size}x${size}/apps/pygitmerge.png
    fi
done

# AppStream metadata
mkdir -p %{buildroot}/usr/share/metainfo
cp packaging/io.github.andreasfreyer.pygitmerge.metainfo.xml %{buildroot}/usr/share/metainfo/

%post
# Drop a stale venv left over from older PyGitMerge versions that
# pip-installed QScintilla into /opt/pygitmerge/venv/. Such venvs break
# across Python minor-version upgrades; all deps now come from RPM.
if [ -d /opt/pygitmerge/venv ]; then
    rm -rf /opt/pygitmerge/venv
fi

gtk-update-icon-cache -f -t /usr/share/icons/hicolor/ 2>/dev/null || true
update-desktop-database /usr/share/applications/ 2>/dev/null || true

echo "PyGitMerge: Installation complete. Run 'pygitmerge' to start."

%preun
if [ "$1" = "0" ]; then
    # Complete removal (not upgrade): drop any leftover venv from older versions
    rm -rf /opt/pygitmerge/venv
fi

%postun
if [ "$1" = "0" ]; then
    rm -rf /opt/pygitmerge
fi
gtk-update-icon-cache -f -t /usr/share/icons/hicolor/ 2>/dev/null || true
update-desktop-database /usr/share/applications/ 2>/dev/null || true

%files
/opt/pygitmerge/
/usr/bin/pygitmerge
/usr/share/applications/pygitmerge.desktop
/usr/share/icons/hicolor/*/apps/pygitmerge.*
/usr/share/metainfo/io.github.andreasfreyer.pygitmerge.metainfo.xml

%changelog
