[app]
title = PrimeHunt
package.name = primehunt
package.domain = org.primehunt
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,wav,ttf
version = 1.0
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 21
android.accept_sdk_license = True
# android.build_tools_version = 30.0.3
android.add_libs = libc++_shared.so

# نسخه‌ها را برای اطمینان از سازگاری قفل کرده‌ایم
requirements = python3==3.10.11,hostpython3==3.10.11,kivy==2.3.0,cython==0.29.33,pyjnius>=1.4.0,arabic-reshaper

[buildozer]
log_level = 2
warn_on_root = 1

[p4a]
# استفاده از شاخه پایدار master به جای develop برای جلوگیری از باگ‌های احتمالی
p4a.branch = master
