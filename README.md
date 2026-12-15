# 日序 2.4 · 实时打卡与密钥保存

[下载安卓 APK](https://github.com/chen20549zero-gif/rixu/raw/refs/heads/main/downloads/Rixu-2.4.apk) · [蒲公英内测页](https://www.pgyer.com/rixu-android-d) · [下载电脑项目](https://github.com/chen20549zero-gif/rixu/archive/refs/heads/main.zip)

APK SHA-256 为 `4b88d22f2bc95eca018542c365df5fe6774b3baede0a6a9580145d3c88090cc0`。

入睡开放时间为 20:00 至次日 05:59，起床为 06:00 至 12:00（含）。过零点在今天页点「昨晚入睡」，记录归前一晚。三餐全天开放，每餐一次，偏离满分时间每 12 分钟扣 1 分，已打最低 1 分，未打 0 分。
安卓首次打开会提示开启使用情况访问权限，授权后返回应用即可。可稍后从「规则」重新授权。

三餐能量估算

点顶部「API 设置」，输入自己的 DeepSeek API Key。默认在本机加密保存（安卓 Keystore、Windows DPAPI），再次打开可直接使用。取消勾选并输入密钥可仅本次使用，点「清除密钥」可删除保存的密钥。点日视图「三餐能量」中的餐次按钮，核对文字与照片，可补充实际食用量。确认发送才会通过 HTTPS 将该餐所选内容发给 DeepSeek Flash，服务商按量收费。内置分析预设无需导入。估算仅供参考，未分析的餐次不计入合计，结果随记录本地保存，编辑该餐图文会清除原估算。周月报可按日期回看。

每日规划

点顶部「每日规划」，输入待办并点「添加」或按回车。勾选完成后会划横线，再次点击可恢复。铅笔按钮编辑，× 删除。每次修改自动保存在本机，未点添加的输入不保存。

点击「日历回顾」中的今天或过去日期可查看和修改清单。日期下方显示完成数 / 总数，绿色对勾代表全部完成。使用月份两侧的箭头切换月份，点「今天」返回。待办按本地自然日记录，不参与打卡评分，也不受计时项目 05:59 结算的影响。

## 分段计时与图文回顾

运动、阅读、娱乐可手填分钟，保存即计分。点击“计时”从当前时刻开始，停止后可继续，间隔不计入。计时日从本地 05:59 开始，到次日 05:59 截止。凌晨 05:59 前点顶部提示可回到前一天计时。计时会替换同项手填值，当天不再允许手填该项。计时结束前及结算前显示待定，报表暂计 0 分。即使关闭程序也会按时间戳计算，未停止的时段自动截到 05:59。设备时间变更可能影响时长。

完成实时打卡、保存手填时长或开始计时后，在「打卡图文」中点「记一笔」。选择项目，按需选具体计时段或全天累计。文字和照片可以只填一个。每条最多 500 字和一张照片，可添加多条。照片压缩为 JPEG，长边最多 1440 像素。可编辑或单独删除图文，原打卡不变。编辑记录不会改变实时打卡时间。

周报、月报底部「图文回顾」支持按日期和项目筛选，还可以搜索笔记中的菜名、书名，点击图片放大。搜索只查文字，不识别照片内容。

安卓 2.0 至 2.3 用户请直接覆盖安装，勿卸载旧版。安卓使用系统文件选择器，只读取你选中的照片。手机图文默认保存在本机，卸载会清除本地记录。主动估算时所选内容会发送给 DeepSeek。电脑升级请先退出旧服务，把程序文件解压到原目录，保留原来的 rixu.db。照片与文字保存在该数据库，退出后可复制备份。

## 运行

在 Windows 上双击启动日序.cmd，或以 Python 3.9+ 运行 `python app.py`。详见[使用说明](使用说明.txt)。

## 安卓版

Android 9+，请保持 System WebView 更新。使用情况访问权限仅用于入睡复核。请在打卡后 48 小时内再次打开。详见 [Android UsageEvents.Event](https://developer.android.com/reference/android/app/usage/UsageEvents.Event) 和 [UsageStatsManager](https://developer.android.com/reference/android/app/usage/UsageStatsManager)。

Windows 构建需要 JDK 17+、Android SDK Platform 35、Build Tools 35.0.0。设好 JAVA_HOME、ANDROID_HOME 后运行 `python android/build.py`。输出目录默认为 android/build，可用 RIXU_BUILD 指定。首次构建会生成签名文件 release.p12 和 signing.local，请私下妥善保管，升级必须使用相同签名。源代码包不含签名文件。

## 测试

运行 `python tests/test_diary.py` 检查实时打卡约束。用 `javac -encoding UTF-8 -d classes android/Review.java tests/ReviewTest.java` 编译亮屏测试，再运行 `java -ea -cp classes cn.rixu.journal.ReviewTest`。




