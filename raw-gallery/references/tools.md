# 可选的本地助手

**随附脚本仅支持 Sony ARW 输入**，需要可读的内嵌预览，且其宽高比与 RAW 匹配。目录模式只选取顶层的 .arw 文件，扩展名不区分大小写。混合目录中的其他格式需另外处理。

**已跑通的组合为 Sony ARW + Codex + GPT-6.3 Astra**。实测机身为 Sony α7CR，运行环境为 Apple Silicon 和 Python 3.13。脚本可单独运行，无需调用模型。其他组合尚未完成同等验证。

以下命令从 Skill 根目录运行。预留完整副本和成片的磁盘空间。工作目录必须在本机且位于源目录之外，每次指定尚不存在的输出目录。

```sh
python3.13 -m venv "$WORK/venv"
PY="$WORK/venv/bin/python"
"$PY" -m pip install -r requirements.txt
"$PY" scripts/gallery.py "$SOURCE" "$WORK/contact" --sheet
"$PY" scripts/gallery.py "$RAW" "$WORK/proof" --mode "$MODE" --title "$TITLE" --english "$ENGLISH"
```

先设置 WORK 为本机工作路径、SOURCE 为源目录。看过联系表后，将 RAW 指向 contact/originals 中的入选文件，按画面选定 MODE 和标题。可复用已有环境。每次运行都会复制输入，包含原片的 originals 目录仅供本机使用。

- 海岸 sea、近景浪花 surf、天空建筑 sky、薄雾 mist、树林 wood、花卉 bloom、静物 food、室内 hall、暖光 amber、夜景 night、黑白 mono。模式只能给出基础显影。
- `--ev` 调整自动基准曝光，`--angle` 正值逆时针。旋转后裁切前，以百分比指定 `--crop 左 上 右 下` 和 `--focus X Y`。后者仅控制明暗重心，不会重新对焦。需要时用 `--font` 指定中英文字体。
- 目录模式仅适用于相同起始参数，默认标题为文件名。不同构图与题注逐张运行。对比 Pairs，放大 Photos，检查 Framed。脚本没有自动选片、主体识别、镜头配置或自动验收能力。
- 最终汇总时按唯一编号归档两个版本，保留原片映射。若在外部继续精修，务必用最终像素重新排版，不能拿初稿的装裱版配最终无框版。
