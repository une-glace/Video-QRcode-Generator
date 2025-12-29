import qrcode
import numpy as np
from stl import mesh
import math

# 1. 基础参数
url = "http://xhslink.com/o/4QCersWbWgk"
target_size = 50.0     # 目标边长 50mm
base_thickness = 5.0   # 整体厚度 5mm
module_height = 2.0    # 二维码凸起/凹槽高度 2mm
hole_diameter = 2.0    # 孔直径 (半径1mm)
hole_offset_top = 2.0  # 圆心距离上边缘 2mm

# 2. 生成二维码矩阵
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=1,
    border=4,
)
qr.add_data(url)
qr.make(fit=True)
matrix = qr.get_matrix()

rows = len(matrix)
cols = len(matrix[0])
module_size = target_size / cols
width = cols * module_size
height = rows * module_size

# 计算孔的位置
hole_x = width / 2.0
hole_y = height - hole_offset_top
hole_radius = hole_diameter / 2.0
# 定义一个比实际孔稍大的“禁区半径”，保证孔周围不生成任何黑色小方块或底座凸起
# 稍微加一点余量 (例如 0.2mm)，确保不会有边缘残留
exclusion_radius = hole_radius + 0.2 

# 3. 辅助函数：生成一个长方体的12个三角形面
def create_box(x0, y0, z0, x1, y1, z1):
    vertices = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]
    ])
    faces = np.array([
        [0,3,1], [1,3,2], [0,1,5], [0,5,4], [1,2,6], [1,6,5],
        [2,3,7], [2,7,6], [3,0,4], [3,4,7], [4,5,6], [4,6,7]
    ])
    box = mesh.Mesh(np.zeros(faces.shape[0], dtype=mesh.Mesh.dtype))
    for i, f in enumerate(faces):
        for j in range(3):
            box.vectors[i][j] = vertices[f[j],:]
    return box

# 判断一个小方块是否与孔冲突
def is_overlap_with_hole(c, r, mod_size, hole_x, hole_y, radius):
    # 计算小方块的中心
    x_center = (c + 0.5) * mod_size
    y_center = (rows - 1 - r + 0.5) * mod_size # 注意 r 是从上往下，坐标 y 是从下往上
    
    # 计算距离
    dist = math.sqrt((x_center - hole_x)**2 + (y_center - hole_y)**2)
    
    # 如果方块中心距离孔心的距离 < (孔半径 + 方块半对角线)，就认为冲突，不生成
    # 方块半对角线 = sqrt(2) * (mod_size/2)
    box_radius = math.sqrt(2) * (mod_size / 2.0)
    
    # 只要稍微沾边就去掉，宁可多去一点，不要残留
    return dist < (radius + box_radius)

# 4. 生成白色底座 (video_qr_base.stl)
z_mid = base_thickness - module_height # 3.0mm
z_top = base_thickness                 # 5.0mm

base_meshes = []

# 4.1 整个底部的厚板 (0 ~ 3mm) - 这个必须有，孔由"负零件"负责切
base_meshes.append(create_box(0, 0, 0, width, height, z_mid))

# 4.2 白色模块部分的凸起 (3mm ~ 5mm)
for r in range(rows):
    for c in range(cols):
        is_black = matrix[r][c]
        if not is_black: # 白色模块
            # 检查是否在孔的位置
            if is_overlap_with_hole(c, r, module_size, hole_x, hole_y, exclusion_radius):
                continue # 如果在孔附近，就不生成这个白色凸起
            
            x0 = c * module_size
            x1 = x0 + module_size
            y0 = (rows - 1 - r) * module_size
            y1 = y0 + module_size
            base_meshes.append(create_box(x0, y0, z_mid, x1, y1, z_top))

combined_base = mesh.Mesh(np.concatenate([m.data for m in base_meshes]))

# 5. 生成黑色二维码部分 (video_qr_code.stl)
code_meshes = []
for r in range(rows):
    for c in range(cols):
        is_black = matrix[r][c]
        if is_black:
            # 检查是否在孔的位置
            if is_overlap_with_hole(c, r, module_size, hole_x, hole_y, exclusion_radius):
                continue # 如果在孔附近，就不生成这个黑色方块
            
            x0 = c * module_size
            x1 = x0 + module_size
            y0 = (rows - 1 - r) * module_size
            y1 = y0 + module_size
            code_meshes.append(create_box(x0, y0, z_mid, x1, y1, z_top))

if code_meshes:
    combined_code = mesh.Mesh(np.concatenate([m.data for m in code_meshes]))
    combined_code.save("video_qr_code_example.stl")
else:
    # 极端情况：全是白色？或者全被孔挖掉了？生成一个空的
    pass

# 6. 生成孔的圆柱体 (hole_cutter.stl)
def create_cylinder(x_center, y_center, z_min, z_max, radius, segments=32):
    angles = np.linspace(0, 2*np.pi, segments, endpoint=False)
    bottom_points = []
    top_points = []
    for angle in angles:
        px = x_center + radius * np.cos(angle)
        py = y_center + radius * np.sin(angle)
        bottom_points.append([px, py, z_min])
        top_points.append([px, py, z_max])
    
    faces = []
    for i in range(segments):
        next_i = (i + 1) % segments
        faces.append([bottom_points[i], bottom_points[next_i], top_points[next_i]])
        faces.append([bottom_points[i], top_points[next_i], top_points[i]])
        
    b_center = [x_center, y_center, z_min]
    t_center = [x_center, y_center, z_max]
    for i in range(segments):
        next_i = (i + 1) % segments
        faces.append([b_center, bottom_points[next_i], bottom_points[i]])
        faces.append([t_center, top_points[i], top_points[next_i]])
        
    np_faces = np.array(faces)
    cyl = mesh.Mesh(np.zeros(np_faces.shape[0], dtype=mesh.Mesh.dtype))
    for i, f in enumerate(np_faces):
        cyl.vectors[i] = f
    return cyl

# 生成负零件圆柱
hole_mesh = create_cylinder(hole_x, hole_y, -1.0, base_thickness + 1.0, hole_diameter/2.0)

# 7. 保存
combined_base.save("video_qr_base_example.stl")
hole_mesh.save("video_qr_hole_example.stl")

print(f"已生成优化后的三个文件:")
print(f"1. video_qr_base_example.stl (已避开孔位生成凸起)")
print(f"2. video_qr_code_example.stl (已避开孔位生成黑块)")
print(f"3. video_qr_hole_example.stl (负零件圆柱)")
