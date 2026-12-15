# RAW Gallery · 摄影选片、精修与影展装裱

[阅读完整修图工作流](raw-gallery/SKILL.md) · [下载 ZIP](https://github.com/resdust/raw-gallery/archive/refs/heads/stella/main.zip) · [可选脚本](raw-gallery/references/tools.md)

这是一套让 Codex 参与审片和精修的摄影工作方法。它从实际拍摄中遇到的失焦、偏色、轮廓重影和批量调色过度等问题中整理而来。每次面对新照片，都先判断画面，再选择工具。

## 作品选集

<p align="center">
  <img src="examples/open-country.jpg" alt="旷野" width="880"><br>
  <strong>旷野</strong>
</p>

<p align="center">
  <img src="examples/sea-mist.jpg" alt="海雾" width="880"><br>
  <strong>海雾</strong>
</p>

<p align="center">
  <img src="examples/in-bud.jpg" alt="含苞" width="450"><br>
  <strong>含苞</strong>
</p>

<p align="center">
  <img src="examples/the-game.jpg" alt="棋局" width="880"><br>
  <strong>棋局</strong>
</p>

<p align="center">
  <img src="examples/sun-and-shadow.jpg" alt="日影" width="880"><br>
  <strong>日影</strong>
</p>

<p align="center">
  <img src="examples/votive-lights.jpg" alt="烛愿" width="450"><br>
  <strong>烛愿</strong>
</p>

<p align="center">
  <img src="examples/intertidal.jpg" alt="潮间" width="880"><br>
  <strong>潮间</strong>
</p>

## 装裱效果

《浅礁》来自本项目早期逐张调色的作品集，展示双语标题、留白与拍摄参数排版。

![浅礁 · Shallow Reef，带双语题注的装裱版](examples/frame.jpg)

## 如何处理一组照片

1. **选片**　按机位与瞬间分组，放大检查真正的主体。前景枝叶很清晰，也可能意味着远处人物没对上焦。
2. **读图**　指出最值得保留的颜色和光线，找出最抢眼的干扰。明确每张图想改善什么、什么情况下应该停手。
3. **试片**　先看代表作，按题材分别处理构图、明暗、颜色和细节。保留同组风格，让不同天气和时段仍有区别。
4. **复审**　去掉边框，同尺寸对照机内预览。主体、色彩或层次退步就回退。原尺寸检查轮廓和焦点，再从整组里淘汰重复画面。
5. **交付**　从同一张定稿输出无框与双语题注装裱版。文件校验和视觉复审分别记录。

## 安装为 Codex Skill

从仓库根目录运行下列命令。若已存在同名 Skill，请先检查旧版本。安装后开启新会话。

```bash
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
test ! -e "$skills/raw-gallery" && cp -R raw-gallery "$skills/"
```

> $raw-gallery 请先看这批照片的机内预览，选出值得精修的作品。保留自然浓郁的色彩，逐张判断哪里值得动，修完后和原片对照，导出无框和装裱两套。

## 可选工具 · 用脚本试一张 Sony ARW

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
| Pairs | 内部审片用的小样 |
| originals | 本机原片副本，保留完整元数据，请勿随成片一起公开 |

## 从一组照片中选片

```bash
.venv/bin/python raw-gallery/scripts/gallery.py "$HOME/Pictures/Sony" "$HOME/raw-contact" --sheet
```

目录模式读取顶层 ARW，每页 20 张。先确认本机空间足够容纳原片副本。脚本不覆盖已有输出目录。选片后用副本显影，每次指定新输出目录。目录显影共用一组设置，用文件名作标题。单张模式支持自定义双语题注。

## 辅助脚本的处理方式与边界

RawPy / LibRaw 用相机白平衡输出 16 位线性数据。NumPy 和 OpenCV 处理亮度曲线、局部明暗、色彩和锐度。机内预览用于估计曝光与全局颜色变换，避免把预览轮廓错位叠回原片。Pillow 输出 JPG，EXIF 缺失的项目留空。输出 JPG 不复制原始 EXIF，但装裱文字会显示日期和设备。

支持带可读预览、宽高比与 RAW 匹配的 Sony ARW。没有专用镜头校正、生成式补画或对焦恢复。使用大文件时请预留内存。交付前请放大检查主体、天空边缘与高光。选集取自逐张调整后的成片，仓库仅收录缩小版，不含原始 ARW。
