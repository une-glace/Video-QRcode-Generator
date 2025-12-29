# Video-QRcode-Generator

Video-QRcode-Generator 用来生成指向视频链接的多种形式二维码文件，包括：
- PNG 图片
- SVG 矢量图
- STL 三维模型（普通版本）
- 带挂孔的 STL 三维模型

这些文件可以用于打印、激光雕刻、3D 打印等场景。

---

## 环境准备

### 1. 克隆项目

在你希望放置项目的目录下执行：

```bash
git clone https://github.com/une-glace/Video-QRcode-Generator.git
cd Video-QRcode-Generator
```

### 2. 创建虚拟环境（推荐使用 conda）

```bash
conda create -n video-qr python=3.10
conda activate video-qr
```

如不使用 conda，也可以用标准 venv 创建虚拟环境。

### 3. 安装依赖

使用 `requirements.txt` 一次性安装：

```bash
pip install -r requirements.txt
```

说明：
- `qrcode[pil]` 用于生成二维码图片/矢量图
- `numpy`、`numpy-stl` 用于生成和保存 STL 三维模型

---

## 脚本概览

仓库根目录下有四个主要脚本：

- `make_qr.py`：生成 PNG 格式二维码图片 `video_qr_example.png`
- `make_qr_svg.py`：生成 SVG 矢量二维码 `video_qr_example.svg`
- `make_qr_stl.py`：生成普通的二维码 3D 模型：
  - `video_qr_base_example.stl`：底座
  - `video_qr_code_example.stl`：二维码方块
- `make_qr_with_hole.py`：生成带挂孔的二维码 3D 模型：
  - `video_qr_base_example.stl`
  - `video_qr_code_example.stl`
  - `video_qr_hole_example.stl`：用于布尔运算挖孔的“负零件”

所有脚本默认使用同一个链接：

- 配置位置：`make_qr.py:3`、`make_qr_svg.py:4`、`make_qr_stl.py:3`、`make_qr_with_hole.py:7`
- 当前值：

```python
url = "http://xhslink.com/o/4QCersWbWgk"
```

你可以把这几处的 `url` 改成你自己的链接，然后重新运行脚本生成属于你自己的二维码。

---

## 生成效果示例

- `readme/video_qr_example.png`：由 `make_qr.py` 生成的 PNG 示例
- `readme/video_qr_example.svg`：由 `make_qr_svg.py` 生成的 SVG 示例

![PNG 示例](readme/video_qr_example.png)

![SVG 示例](readme/video_qr_example.svg)

---

## 各脚本使用说明

以下命令都在项目根目录 `Video-QRcode-Generator` 下运行，假设你已经激活了虚拟环境（conda 或 venv）。

### 1. 生成 PNG 图片：`make_qr.py`

运行：

```bash
python make_qr.py
```

效果：
- 在当前目录下生成 `video_qr_example.png`
- 图片是一个普通的黑白二维码，适合用于：
  - 普通打印
  - 显示在屏幕上
  - 贴纸等平面用途

如需修改：
- 链接：修改 `url` 变量
- 图像尺寸/边框：可以调整脚本中的
  - `version`
  - `error_correction`
  - `box_size`
  - `border`

### 2. 生成 SVG 矢量图：`make_qr_svg.py`

运行：

```bash
python make_qr_svg.py
```

效果：
- 在当前目录下生成 `video_qr_example.svg`
- 优点：
  - 矢量格式，放大缩小不会失真
  - 适合导入到 AI、Inkscape、激光雕刻软件等继续加工

可调整项：
- 同样通过修改 `url` 替换二维码内容
- 如需调整边框和尺寸，修改 `box_size` 和 `border`

### 3. 生成普通二维码 STL：`make_qr_stl.py`

运行：

```bash
python make_qr_stl.py
```

效果：
- 生成两个 STL 文件：
  - `video_qr_base_example.stl`：带高度的底座
  - `video_qr_code_example.stl`：二维码的凸起方块

主要参数位置（都在文件开头）：

```python
url = "..."                 # 二维码内容
module_size = 1.0           # 单个模块初始尺寸，后面会缩放到 50mm 总宽
base_thickness = 5.0        # 底座总厚度
module_height = 2.0         # 二维码模块高度
```

脚本逻辑：
- 使用 `qrcode` 生成矩阵 `matrix`
- 根据矩阵计算总宽高，并缩放到约 50mm
- 先生成一个整体底板，再根据矩阵生成顶部的方块

使用方法：
- 在 3D 软件（如 Fusion 360、Blender）或切片软件（如 Cura、PrusaSlicer、Bambu Studio）中：
  - 导入 `video_qr_base_example.stl` 和 `video_qr_code_example.stl`，并加载为一个零件
  - 可以为不同 STL 分配不同材料或颜色

在 Bambu Studio 中导入两个 STL 后，界面类似下图，红框处为模型修复按钮，需要点击一次进行自动修复：

![STL 修复入口](readme/stl_1.png)

点击后会进入修复界面，如下图，等待约 2 秒，修复完成后即可继续切片：

![STL 修复过程](readme/stl_2.png)

### 4. 生成带挂孔的二维码 STL：`make_qr_with_hole.py`

运行：

```bash
python make_qr_with_hole.py
```

效果：
- 生成三个 STL 文件：
  - `video_qr_base_example.stl`：带侧面凸起和局部挖空的底座
  - `video_qr_code_example.stl`：避开孔位置的黑色方块
  - `video_qr_hole_example.stl`：圆柱体“负零件”，用于在 CAD 中做布尔差集挖孔

关键参数位置：`make_qr_with_hole.py:7-12`

```python
url = "..."                 # 二维码内容
target_size = 50.0         # 整个二维码目标边长 (mm)
base_thickness = 5.0       # 整体厚度 (mm)
module_height = 2.0        # 模块高度 (mm)
hole_diameter = 2.0        # 挂孔直径 (mm)
hole_offset_top = 2.0      # 孔中心距离上边缘的距离 (mm)
```

孔位逻辑：
- 默认孔开在二维码上边缘中间的位置
- 脚本会自动避免：
  - 在孔附近生成黑色块
  - 在孔区域生成白色凸起
- 这样在实际挖孔后，不会出现残留的小方块干扰挂绳/金属环

使用方法示例：
- 在切片软件（如 Bambu Studio）中，将三个 STL 导入同一零件中：
  1. 导入 `video_qr_base_example.stl`、`video_qr_code_example.stl` 和 `video_qr_hole_example.stl`
  2. 以 `video_qr_base_example.stl` 作为底座，选择布尔差集运算，使用 `video_qr_hole_example.stl` 作为减去的圆柱体
  3. 保留 `video_qr_code_example.stl` 作为二维码凸起部分

布尔运算在 Bambu Studio 中的大致界面和选项参见下图，按照图中的设置进行操作即可：

![带孔 STL 布尔运算示意](readme/stl_hole.png)

---

## 常见问题

### 1. 运行脚本时报 `ModuleNotFoundError`

通常是没有安装依赖，确认执行过：

```bash
pip install -r requirements.txt
```

### 2. 生成的 STL 很小或很大

修改 `make_qr_stl.py` 或 `make_qr_with_hole.py` 中的：

```python
target_size = 50.0  # 或者 module_size 的缩放逻辑
```

把 `50.0` 改成你希望的边长（单位是毫米）。如果你的切片软件有统一缩放，也可以直接在切片软件中放大/缩小。

### 3. 修改二维码内容

只要改四个脚本里最上方的 `url` 字符串即可。建议四处保持一致，方便维护。

---
