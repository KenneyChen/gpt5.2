# 汽车刹车踏板原理 3D 科普

本目录包含《刹车踏板如何让车减速？》的可复现制作代码与下载页源码。

## 内容

- `src/`：Blender/ModernGL 风格的程序化建模、镜头、标注、台湾国语配音和音轨脚本
- `web/`：免登录下载页面、简体中文字幕和封面

## 本地运行

```bash
python src/motion.py demo
python src/simplewide.py
python src/simpletall.py
```

渲染依赖 Blender、FFmpeg、ModernGL、NumPy、Pillow、SciPy 和 sherpa-onnx。完整视频文件未纳入 Git，发布下载页里的 MP4 由构建产物提供。

## 规格

- 横屏 1920×1080，16:9
- 竖屏 1080×1920，9:16
- 台湾国语配音
- 简体中文字幕
