# CPU 对接主板 3D 科普视频

这组脚本生成 CPU 如何精准对接 LGA 主板插槽的 3D 科普视频，包含竖屏 9:16 和横屏 16:9 流程。

## 脚本

- `geo.py`：几何体和网格工具
- `models.py`：CPU、插槽、压盖、压杆和弹片模型
- `stage.py`：实时渲染上下文、材质和合成
- `movie.py`：竖屏镜头编排
- `wide.py`：横屏版排版
- `typography.py`：标题、标签、字幕和章节条
- `speech.py`：中文旁白生成
- `sound.py`：旁白、音效和背景音乐混音
- `render.py`：分段渲染
- `pack.py`：合并视频、音频和章节
- `retake.py`：重点旁白重录
- `verify_audio.py`：旁白识别复核
- `finish.py`：批量完成后处理
- `legacy_blender_scene.py`：早期 Blender 场景原型

## 运行环境

需要 Blender、FFmpeg、Python 3、ModernGL、SciPy、NumPy、Pillow 和 `sherpa-onnx`。

模型和渲染资源体积较大，按 `.gitignore` 规则放在本地工作目录，不进入 Git 仓库。

## 基本流程

在包含模型文件和本地 Python 依赖的工作目录中运行：

```bash
python speech.py
python sound.py
python render.py 0 18
python wide.py 0 18
python pack.py clip wide
```

脚本默认使用本地模型与资源路径。生成的视频、音频、帧图和模型文件都被根目录 `.gitignore` 过滤。
