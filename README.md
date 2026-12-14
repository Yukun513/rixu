# 日序 2.0

用实时打卡和时长汇报生成每日雷达图、周报和月报。电脑端使用 Python 标准库和 SQLite，安卓端用 Java 接入系统亮灭屏事件，WebView 和电脑端共用 index.html 中的评分函数与界面。两端均离线保存，彼此独立。

## 下载

- [安卓 2.0 安装包](https://github.com/chen20549zero-gif/rixu/raw/refs/heads/main/downloads/Rixu-2.0.apk)（Android 9 及以上，已签名，尚未在真机上验证亮屏复核）
- [下载完整项目](https://github.com/chen20549zero-gif/rixu/archive/refs/heads/main.zip)（解压后可在电脑运行）

APK SHA-256 为 `5cde6c7581fc30d636d103cb7c571b66f0e95a503816730aafea520875ca8609`。

## 运行

在 Windows 上双击启动日序.cmd，或以 Python 3.9+ 运行 `python app.py`。详见[使用说明](使用说明.txt)。

## 安卓版

Android 9+，请保持 System WebView 更新。使用情况访问权限仅用于入睡复核。请在打卡后 48 小时内再次打开。详见 [Android UsageEvents.Event](https://developer.android.com/reference/android/app/usage/UsageEvents.Event) 和 [UsageStatsManager](https://developer.android.com/reference/android/app/usage/UsageStatsManager)。

Windows 构建需要 JDK 17+、Android SDK Platform 35、Build Tools 35.0.0。设好 JAVA_HOME、ANDROID_HOME 后运行 `python android/build.py`。输出目录默认为 android/build，可用 RIXU_BUILD 指定。首次构建会生成签名文件 release.p12 和 signing.local，请私下妥善保管，升级必须使用相同签名。源代码包不含签名文件。

## 测试

运行 `python tests/test_diary.py` 检查实时打卡约束。用 `javac -encoding UTF-8 -d classes android/Review.java tests/ReviewTest.java` 编译亮屏测试，再运行 `java -ea -cp classes cn.rixu.journal.ReviewTest`。

