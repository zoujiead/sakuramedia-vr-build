# sakuramedia-vr-build

给 [tinypinglite/sakuramedia](https://github.com/tinypinglite/sakuramedia) 加「应用内 VR 播放」的补丁仓库。

本仓库只有补丁和构建脚本，**不含整份源码**：Actions 会把上游源码拉到基线提交
`b1fef60`，打上 `patch/part-*`，再编译。所以上游再怎么更新，这里也不用跟着搬代码。

## 用法（iPad / iPhone）

1. 打开本仓库 **Actions** → 左侧 `Build VR Client` → 右上 **Run workflow**
   - `build_ios` 保持勾选；需要 APK 时再勾 `build_android`
2. 跑完（约 8–12 分钟）点进这次运行，页面底部 **Artifacts** 下载
   `sakuramedia-vr-ios-unsigned`
3. 解压得到 `sakuramedia-vr-ios.ipa`，用 AltStore / SideStore / Sideloadly 自签装到 iPad
   - 免费 Apple ID 证书 7 天有效，到期重签即可，不用重新构建
4. iPad 第一次运行要去「设置 → 隐私与安全性 → 开发者模式」打开开发者模式并重启

## 补丁内容

- Android：Media3 同款 UV 球网格（半径 50、36 纬 × 72 经、FOV 90°、Z_NEAR 0.1）
- iOS：SceneKit 球面 + 平面 2D，与 Android 同一套参数
- 25 px = 1°、触控俯仰 ±45°、手指与陀螺仪各记一份角度再叠加
- 7 档模式（普通 2D / 360 / 180 / 360·180 SBS / 360·180 OU），按番号记忆

## 上游更新后

把 workflow 里 `env.UPSTREAM_REF` 改成新的提交，看看补丁还能不能干净应用；
不能就重新生成：`git diff <base> > vr.patch`，再按 650 行切成 `patch/part-*`
（`cat patch/part-*` 能还原，顺序靠文件名排序）。
