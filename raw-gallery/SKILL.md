---
name: raw-gallery
description: 使用本地脚本筛选和显影 Sony ARW 照片，按场景调色，生成无框 JPG、附中英文标题和 EXIF 参数的影展装裱版及前后对照。Use for non-generative Sony RAW processing, contact sheets and paired gallery exports.
---

# RAW Gallery

## 先看照片

- 在本机磁盘建立独立工作区。源卡只读，所有输出、缓存和虚拟环境都留在本机。确认有足够空间存放完整副本。脚本会把每个输入复制到新输出目录的 `originals/` 再解码。已复制的文件可供后续步骤使用。不要上传或删除原片。
- 以下命令从本 Skill 目录执行。用 Python 3.13 虚拟环境安装 `requirements.txt`，优先复用现有环境。将 `$PY` 设为虚拟环境的 Python 绝对路径。输出目录须尚不存在，且在源目录之外。
- 批量选片时运行 `"$PY" scripts/gallery.py "$SOURCE" "$WORK/contact" --sheet`，按文件名逐页查看。跳过连拍重复、不可恢复的高光和主体失焦。放大确认焦点落在真正的主体，尤其是有前景枝叶的远景。数量是参考，无法达到时说明原因。
- 根据画面为每张入选作品选一个预设，判断地平线、裁切、亮部和主体位置。用一两张代表作检验风格，再按用户反馈处理全组。

## 显影和装裱

```sh
"$PY" scripts/gallery.py "$RAW" "$WORK/take-01" --mode sea --ev -0.66 --focus 62 57 --angle 0.6 --title 长岸 --english "The Long Coast"
```

- 海岸用 sea，近景浪花用 surf，天空建筑用 sky，薄雾用 mist，树林用 wood，花卉用 bloom，静物用 food，室内用 hall，暖光用 amber，蓝调用 night，黑白用 mono。
- `--focus X Y` 是旋转后、裁切前画面的横纵百分比，只调整局部明暗。不能修复失焦。可选 `--crop 左 上 右 下` 也用百分比。正角度逆时针。曝光补偿相对自动基准。每轮换新输出目录。
- 不同标题或场景逐张运行。目录模式仅适用于相同预设、以文件名为标题的照片。需要双目录交付时，将每张结果中的 Photos 和 Framed 对应 JPG 按相同唯一编号汇总到新目录。保留原片映射，避免重名覆盖。
- 在 Pairs 中比较色相和高光，再看 Photos 的原尺寸主体、天空交界和暗部。若有轮廓色带，检查色彩变换，避免把预览图色差逐像素叠回 RAW。检查 Framed 的中文、行距、镜头和曝光值，缺失数据留空。报告实际复核范围与局限，交付两个版本及对比图。
