1  [app]
2  title = PrimeHunt
3  package.name = primehunt
4  package.domain = org.primehunt
5  source.dir = .
6  source.include_exts = py,png,jpg,kv,atlas,json,wav,ttf
7  version = 1.0
8  orientation = portrait
9  fullscreen = 0
10 android.permissions = INTERNET
11 android.api = 33
12 android.minapi = 24
13 android.ndk = 25b
14 android.accept_sdk_license = True
15 android.build_tools_version = 30.0.3
16 requirements = python3==3.10.12,kivy==2.3.0,Cython==0.29.33,pyjnius>=1.4.0,arabic-reshaper,python-bidi
17 [p4a]
18 p4a.branch = develop
