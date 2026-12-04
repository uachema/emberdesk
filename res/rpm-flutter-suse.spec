Name:       emberdesk
Version:    1.5.3
Release:    0
Summary:    Remote desktop by Emberloop Studio
License:    AGPL-3.0-only
URL:        https://emberloopstudio.com
Vendor:     Emberloop Studio
Requires:   gtk3 libxcb1 libXfixes3 alsa-utils libXtst6 libva2 gstreamer-plugins-base gstreamer-plugin-pipewire
Recommends: libayatana-appindicator3-1 xdotool libdrm.so.2()(64bit) libEGL.so.1()(64bit) libGLESv2.so.2()(64bit)
Provides:   libdesktop_drop_plugin.so()(64bit), libdesktop_multi_window_plugin.so()(64bit), libfile_selector_linux_plugin.so()(64bit), libflutter_custom_cursor_plugin.so()(64bit), libflutter_linux_gtk.so()(64bit), libscreen_retriever_plugin.so()(64bit), libtray_manager_plugin.so()(64bit), liburl_launcher_linux_plugin.so()(64bit), libwindow_manager_plugin.so()(64bit), libwindow_size_plugin.so()(64bit), libtexture_rgba_renderer_plugin.so()(64bit)
# libdrmtap is dlopen-ed by the root service only when DRM capture is on, and falls back if it cannot
# load, so its own dependencies (newer glibc, EGL, libdrm) must not become requirements of the package.
%global __requires_exclude_from ^/usr/lib/emberdesk/.*$
%global __provides_exclude_from ^/usr/lib/emberdesk/.*$

# https://docs.fedoraproject.org/en-US/packaging-guidelines/Scriptlets/

%description
EmberDesk is a remote desktop app by Emberloop Studio, based on RustDesk.

%prep
# we have no source, so nothing here

%build
# we have no source, so nothing here

# %global __python %{__python3}

%install

mkdir -p "%{buildroot}/usr/share/emberdesk" && cp -r ${HBB}/flutter/build/linux/x64/release/bundle/* -t "%{buildroot}/usr/share/emberdesk"
mkdir -p "%{buildroot}/usr/bin"
install -Dm 644 $HBB/res/emberdesk.service -t "%{buildroot}/usr/share/emberdesk/files"
install -Dm 644 $HBB/res/emberdesk.desktop -t "%{buildroot}/usr/share/emberdesk/files"
install -Dm 644 $HBB/res/emberdesk-link.desktop -t "%{buildroot}/usr/share/emberdesk/files"
install -Dm 644 $HBB/res/128x128@2x.png "%{buildroot}/usr/share/icons/hicolor/256x256/apps/emberdesk.png"
install -Dm 644 $HBB/res/scalable.svg "%{buildroot}/usr/share/icons/hicolor/scalable/apps/emberdesk.svg"
mkdir -p "%{buildroot}/usr/lib/emberdesk"
so=$(find "${DRMTAP_PREBUILT_DIR:-${HBB}/third_party/libdrmtap/build-pkg}" -maxdepth 1 -type f -name 'libdrmtap.so.0.*' 2>/dev/null || true)
if [ -n "$so" ]; then install -Dm 755 "$so" -t "%{buildroot}/usr/lib/emberdesk"; ln -s "$(basename "$so")" "%{buildroot}/usr/lib/emberdesk/libdrmtap.so.0"; fi

%files
/usr/share/emberdesk/*
/usr/lib/emberdesk
/usr/share/emberdesk/files/emberdesk.service
/usr/share/icons/hicolor/256x256/apps/emberdesk.png
/usr/share/icons/hicolor/scalable/apps/emberdesk.svg
/usr/share/emberdesk/files/emberdesk.desktop
/usr/share/emberdesk/files/emberdesk-link.desktop

%changelog
# let's skip this for now

%pre
# can do something for centos7
case "$1" in
  1)
    # for install
  ;;
  2)
    # for upgrade
    systemctl stop emberdesk || true
  ;;
esac

%post
cp /usr/share/emberdesk/files/emberdesk.service /etc/systemd/system/emberdesk.service
cp /usr/share/emberdesk/files/emberdesk.desktop /usr/share/applications/
cp /usr/share/emberdesk/files/emberdesk-link.desktop /usr/share/applications/
ln -sf /usr/share/emberdesk/emberdesk /usr/bin/emberdesk
systemctl daemon-reload
systemctl enable emberdesk
systemctl start emberdesk
update-desktop-database

%preun
case "$1" in
  0)
    # for uninstall
    systemctl stop emberdesk || true
    systemctl disable emberdesk || true
    rm /etc/systemd/system/emberdesk.service || true
  ;;
  1)
    # for upgrade
  ;;
esac

%postun
case "$1" in
  0)
    # for uninstall
    rm /usr/bin/emberdesk || true
    rmdir /usr/lib/emberdesk || true
    rmdir /usr/local/emberdesk || true
    rmdir /usr/share/emberdesk || true
    rm /usr/share/applications/emberdesk.desktop || true
    rm /usr/share/applications/emberdesk-link.desktop || true
    update-desktop-database
  ;;
  1)
    # for upgrade
    rmdir /usr/lib/emberdesk || true
    rmdir /usr/local/emberdesk || true
  ;;
esac
