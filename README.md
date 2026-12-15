# RAW Gallery · 从索尼原片到影展装裱

在本机用一张 Sony ARW 输出无框照片、双语题注装裱版和前后对照。可作为 Codex Skill 使用，也可以直接运行 Python。照片处理全程离线，无需账号、API、RawTherapee 或 darktable。

**左边是相机内嵌 JPEG，右边是同一张 RAW 的显影结果。** 两边应用相同的旋转和裁切。相机预览可能带有机内镜头校正，边缘视野会略有差异。

![长岸，海岸岩柱与浪花](examples/sea.jpg)

[下载仓库 ZIP](https://github.com/resdust/raw-gallery/archive/refs/heads/stella/main.zip) · [查看装裱示例](examples/frame.jpg) · [Skill 指令](raw-gallery/SKILL.md)

## 快速试一张

在 macOS 上用 Python 3.13 和 Git。把 `RAW` 改成你的照片路径，输出目录选本机新路径。

```bash
git clone https://github.com/resdust/raw-gallery.git
cd raw-gallery
python3.13 -m venv .venv
.venv/bin/python -m pip install -r raw-gallery/requirements.txt
RAW="$HOME/Pictures/DSC00001.ARW"
.venv/bin/python raw-gallery/scripts/gallery.py "$RAW" "$HOME/raw-gallery-demo" \
  --mode sea --ev -0.66 --focus 62 57 --angle 0.6 --title 长岸 --english "The Long Coast"
```

下载 ZIP 的用户可直接在解压目录从创建虚拟环境开始。Windows 下使用 `.venv\Scripts\python.exe`。其他系统建议通过 `--font` 指定支持中英文的本地字体。实测环境为 Apple Silicon、Python 3.13、Sony α7CR 和 FE 24–70mm F2.8 GM II。

| 输出目录 | 内容 |
| --- | --- |
| Photos | 无框 sRGB JPG，质量 97，4:4:4，300 DPI 标记 |
| Framed | 暖白装裱，标题、日期、机身、镜头和曝光信息 |
| Pairs | 可分享的小尺寸前后对照 |
| originals | 本机原片副本，保留完整元数据，请勿随成片一起公开 |

## 安装为 Codex Skill

从仓库根目录运行下列命令。若已存在同名 Skill，请先检查旧版本。安装后开启新会话。

```bash
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
test ! -e "$skills/raw-gallery" && cp -R raw-gallery "$skills/"
```

> $raw-gallery 用本地脚本筛选我的 Sony ARW，先复制到本机，检查对焦，选 10 张构图不同的照片。海景保留原有水色，静物突出主体，导出无框和双语装裱两套。

## 从一组照片中选片

```bash
.venv/bin/python raw-gallery/scripts/gallery.py "$HOME/Pictures/Sony" "$HOME/raw-contact" --sheet
```

目录模式读取顶层 ARW，每页 20 张。先确认本机空间足够容纳原片副本。脚本不覆盖已有输出目录。选片后用副本显影，每次指定新输出目录。目录显影共用一组设置，用文件名作标题。单张模式支持自定义双语题注。

## 八组实拍配方

下表给出本文全部示例的实参。相同流程适用于自己的 ARW。曝光相对自动基准调整，主体位置只控制局部明暗，无法补救失焦。坐标均为旋转后、裁切前的百分比，正角度逆时针。默认会略裁外沿以避开解码边界和旋转黑角。

| 标题 | --mode | --ev | --focus | --angle | --crop 左 上 右 下 |
| --- | --- | --- | --- | --- | --- |
| 长岸 | sea | -0.66 | 62 57 | 0.6 | 0 0 100 100 |
| 雾岸 | mist | -0.22 | 52 66 | 0 | 4 13 96 94 |
| 午后 | food | -0.52 | 34 50 | 0 | 0 0 100 100 |
| 双塔 | sky | -0.38 | 32 50 | 0 | 5 10 80 100 |
| 含苞 | bloom | -0.47 | 43 53 | 0 | 9 14 92 94 |
| 站台 | amber | -0.63 | 50 55 | -1 | 0 7 88 90 |
| 尾流 | mono | -0.25 | 50 54 | 0 | 0 0 100 100 |
| 新月 | night | -1.06 | 48 45 | 0 | 0 0 100 100 |

另外可用 `surf` 处理近景浪花、`wood` 处理树林、`hall` 处理室内建筑。

### 雾岸 · 湖面与远树

![雾岸 · 湖面与远树，左为机内预览，右为显影结果](examples/mist.jpg)

### 午后 · 咖啡与瓷器

![午后 · 咖啡与瓷器，左为机内预览，右为显影结果](examples/food.jpg)

### 双塔 · 建筑与天空

![双塔 · 建筑与天空，左为机内预览，右为显影结果](examples/sky.jpg)

### 含苞 · 浅景深花卉

![含苞 · 浅景深花卉，左为机内预览，右为显影结果](examples/bloom.jpg)

### 站台 · 室内混合光

![站台 · 室内混合光，左为机内预览，右为显影结果](examples/amber.jpg)

### 尾流 · 黑白纹理

![尾流 · 黑白纹理，左为机内预览，右为显影结果](examples/mono.jpg)

### 新月 · 暮色城市

![新月 · 暮色城市，左为机内预览，右为显影结果](examples/night.jpg)

## 装裱效果

《浅礁》来自本项目早期逐张调色的作品集，展示双语标题、留白与拍摄参数排版。

![浅礁 · Shallow Reef，带双语题注的装裱版](examples/frame.jpg)

## 处理方式与边界

RawPy / LibRaw 用相机白平衡输出 16 位线性数据。NumPy 和 OpenCV 处理亮度曲线、局部明暗、色彩和锐度。机内预览用于估计曝光与全局颜色变换，避免把预览轮廓错位叠回原片。Pillow 输出 JPG，EXIF 缺失的项目留空。输出 JPG 不复制原始 EXIF，但装裱文字会显示日期和设备。

支持带可读预览、宽高比与 RAW 匹配的 Sony ARW。没有专用镜头校正、生成式补画或对焦恢复。使用大文件时请预留内存。交付前请放大检查主体、天空边缘与高光。仓库仅提供缩小示例和参数，不含原始 ARW；其他素材会有不同的光线和色彩。
