# RAW Gallery · 通用摄影后期 Skill

[阅读完整修图工作流](raw-gallery/SKILL.md) · [下载 ZIP](https://github.com/resdust/raw-gallery/archive/refs/heads/stella/main.zip) · [可选脚本](raw-gallery/references/tools.md)

适用于不同相机品牌和手机照片的摄影后期工作流。Agent 逐张选片、读图、精修和复审，按需交付无框照片与双语题注装裱版。

| 范围 | 说明 |
| --- | --- |
| 工作流 | 不限定相机品牌、Agent 或模型。根据素材和本地工具选择处理方式，RAW 先显影，JPEG 等已成像照片直接从原图副本调整。 |
| 随附脚本 | 当前仅接收 **Sony ARW**，需有可读取且宽高比与原片匹配的内嵌预览。其他格式请使用对应的解码或修图工具。 |
| 已跑通的组合 | **Sony ARW + Codex + GPT-6.3 Astra**。已完成选片、显影、逐张调色、复审和双版本 JPG 导出。 |

上述组合是实测记录。其他设备、格式和 Agent 组合尚未做同等的端到端验证。

## 使用效果

<table>
  <tr>
    <td align="center" valign="middle" width="50%"><a href="examples/open-country.jpg"><img src="examples/open-country.jpg" alt="旷野" width="380"></a><br>旷野</td>
    <td align="center" valign="middle" width="50%"><a href="examples/sea-mist.jpg"><img src="examples/sea-mist.jpg" alt="海雾" width="380"></a><br>海雾</td>
  </tr>
  <tr>
    <td align="center" valign="middle" width="50%"><a href="examples/in-bud.jpg"><img src="examples/in-bud.jpg" alt="含苞" width="178"></a><br>含苞</td>
    <td align="center" valign="middle" width="50%"><a href="examples/the-game.jpg"><img src="examples/the-game.jpg" alt="棋局" width="380"></a><br>棋局</td>
  </tr>
  <tr>
    <td align="center" valign="middle" width="50%"><a href="examples/sun-and-shadow.jpg"><img src="examples/sun-and-shadow.jpg" alt="日影" width="380"></a><br>日影</td>
    <td align="center" valign="middle" width="50%"><a href="examples/votive-lights.jpg"><img src="examples/votive-lights.jpg" alt="烛愿" width="178"></a><br>烛愿</td>
  </tr>
  <tr>
    <td align="center" valign="middle" width="50%"><a href="examples/intertidal.jpg"><img src="examples/intertidal.jpg" alt="潮间" width="380"></a><br>潮间</td>
    <td align="center" valign="middle" width="50%"><a href="examples/frame.jpg"><img src="examples/frame.jpg" alt="浅礁 · 双语装裱" width="380"></a><br>浅礁 · 双语装裱</td>
  </tr>
</table>

## 如何处理一组照片

1. **选片**　按机位与瞬间分组，放大检查真正的主体。前景枝叶很清晰，也可能意味着远处人物没对上焦。
2. **读图**　指出最值得保留的颜色和光线，找出最抢眼的干扰。明确每张图想改善什么、什么情况下应该停手。
3. **试片**　先看代表作，按题材分别处理构图、明暗、颜色和细节。保留同组风格，让不同天气和时段仍有区别。
4. **复审**　去掉边框，同尺寸对照机内预览。主体、色彩或层次退步就回退。原尺寸检查轮廓和焦点，再从整组里淘汰重复画面。
5. **交付**　从同一张定稿输出无框与双语题注装裱版。文件校验和视觉复审分别记录。

## 在 Agent 中使用

[下载并解压](https://github.com/resdust/raw-gallery/archive/refs/heads/stella/main.zip)，找到包含 `SKILL.md` 的 `raw-gallery/` 子目录。

- **支持 Agent Skills 的客户端**可将该子目录完整复制到所用 Agent 的技能目录，按客户端的方式启用 `raw-gallery`。
- **能读取文件的 Agent** 可以先阅读 [SKILL.md](raw-gallery/SKILL.md)，再按其中的流程处理照片。可选脚本的相对路径以该文件所在目录为准。

示例请求

> 请使用 raw-gallery，先看这组照片的机内预览，选出值得精修的作品。保留自然浓郁的色彩，逐张判断哪里值得调整。修完后和原片对照，导出无框和装裱两套。

视觉审片需要 Agent 能查看图片。直接交付成片还需要本地文件权限和可用的修图工具。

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

## 用脚本生成 ARW 选片联系表

```bash
.venv/bin/python raw-gallery/scripts/gallery.py "$HOME/Pictures/Sony" "$HOME/raw-contact" --sheet
```

目录模式读取顶层 ARW，每页 20 张。先确认本机空间足够容纳原片副本。脚本不覆盖已有输出目录。选片后用副本显影，每次指定新输出目录。目录显影共用一组设置，用文件名作标题。单张模式支持自定义双语题注。

## 辅助脚本的处理方式与边界

RawPy / LibRaw 用相机白平衡输出 16 位线性数据。NumPy 和 OpenCV 处理亮度曲线、局部明暗、色彩和锐度。机内预览用于估计曝光与全局颜色变换，避免把预览轮廓错位叠回原片。Pillow 输出 JPG，EXIF 缺失的项目留空。输出 JPG 不复制原始 EXIF，但装裱文字会显示日期和设备。

没有专用镜头校正、生成式补画或对焦恢复。使用大文件时请预留内存。交付前请放大检查主体、天空边缘与高光。
