import qrcode

url = "http://xhslink.com/o/4QCersWbWgk"

module_size = 1.0
base_thickness = 5.0
module_height = 2.0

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

module_size = 50.0 / cols

width = cols * module_size
height = rows * module_size


def write_facet(f, normal, v1, v2, v3):
    f.write("facet normal {:.6f} {:.6f} {:.6f}\n".format(*normal))
    f.write("  outer loop\n")
    f.write("    vertex {:.6f} {:.6f} {:.6f}\n".format(*v1))
    f.write("    vertex {:.6f} {:.6f} {:.6f}\n".format(*v2))
    f.write("    vertex {:.6f} {:.6f} {:.6f}\n".format(*v3))
    f.write("  endloop\n")
    f.write("endfacet\n")


def write_box(f, x0, y0, z0, x1, y1, z1):
    v000 = (x0, y0, z0)
    v100 = (x1, y0, z0)
    v010 = (x0, y1, z0)
    v110 = (x1, y1, z0)
    v001 = (x0, y0, z1)
    v101 = (x1, y0, z1)
    v011 = (x0, y1, z1)
    v111 = (x1, y1, z1)

    write_facet(f, (0.0, 0.0, -1.0), v000, v100, v010)
    write_facet(f, (0.0, 0.0, -1.0), v100, v110, v010)

    write_facet(f, (0.0, 0.0, 1.0), v001, v011, v101)
    write_facet(f, (0.0, 0.0, 1.0), v101, v011, v111)

    write_facet(f, (0.0, -1.0, 0.0), v000, v001, v100)
    write_facet(f, (0.0, -1.0, 0.0), v100, v001, v101)

    write_facet(f, (0.0, 1.0, 0.0), v010, v110, v011)
    write_facet(f, (0.0, 1.0, 0.0), v110, v111, v011)

    write_facet(f, (-1.0, 0.0, 0.0), v000, v010, v001)
    write_facet(f, (-1.0, 0.0, 0.0), v010, v011, v001)

    write_facet(f, (1.0, 0.0, 0.0), v100, v101, v110)
    write_facet(f, (1.0, 0.0, 0.0), v101, v111, v110)


with open("video_qr_base_example.stl", "w", encoding="utf-8") as f:
    f.write("solid qr_base\n")
    write_facet(f, (0.0, 0.0, -1.0), (0.0, 0.0, 0.0), (width, 0.0, 0.0), (0.0, height, 0.0))
    write_facet(f, (0.0, 0.0, -1.0), (width, 0.0, 0.0), (width, height, 0.0), (0.0, height, 0.0))

    H = [[base_thickness - (module_height if matrix[r][c] else 0.0) for c in range(cols)] for r in range(rows)]

    for r in range(rows):
        for c in range(cols):
            z_top = H[r][c]
            y0 = (rows - 1 - r) * module_size
            y1 = y0 + module_size
            x0 = c * module_size
            x1 = x0 + module_size
            write_facet(f, (0.0, 0.0, 1.0), (x0, y0, z_top), (x0, y1, z_top), (x1, y0, z_top))
            write_facet(f, (0.0, 0.0, 1.0), (x1, y0, z_top), (x0, y1, z_top), (x1, y1, z_top))

    for r in range(rows):
        for c in range(cols - 1):
            hL = H[r][c]
            hR = H[r][c + 1]
            if hL == hR:
                continue
            y0 = (rows - 1 - r) * module_size
            y1 = y0 + module_size
            x = (c + 1) * module_size
            z0 = min(hL, hR)
            z1 = max(hL, hR)
            if hL > hR:
                write_facet(f, (1.0, 0.0, 0.0), (x, y0, z0), (x, y1, z0), (x, y1, z1))
                write_facet(f, (1.0, 0.0, 0.0), (x, y0, z0), (x, y1, z1), (x, y0, z1))
            else:
                write_facet(f, (-1.0, 0.0, 0.0), (x, y1, z0), (x, y0, z0), (x, y1, z1))
                write_facet(f, (-1.0, 0.0, 0.0), (x, y1, z1), (x, y0, z0), (x, y0, z1))

    for r in range(rows - 1):
        for c in range(cols):
            hB = H[r + 1][c]
            hT = H[r][c]
            if hB == hT:
                continue
            x0 = c * module_size
            x1 = x0 + module_size
            y = (rows - 1 - (r + 1)) * module_size
            z0 = min(hB, hT)
            z1 = max(hB, hT)
            if hT > hB:
                write_facet(f, (0.0, -1.0, 0.0), (x0, y + module_size, z0), (x1, y + module_size, z0), (x1, y + module_size, z1))
                write_facet(f, (0.0, -1.0, 0.0), (x0, y + module_size, z0), (x1, y + module_size, z1), (x0, y + module_size, z1))
            else:
                write_facet(f, (0.0, 1.0, 0.0), (x1, y, z0), (x0, y, z0), (x1, y, z1))
                write_facet(f, (0.0, 1.0, 0.0), (x1, y, z1), (x0, y, z0), (x0, y, z1))

    for r in range(rows):
        z = H[r][0]
        y0 = (rows - 1 - r) * module_size
        y1 = y0 + module_size
        x = 0.0
        write_facet(f, (-1.0, 0.0, 0.0), (x, y0, 0.0), (x, y1, 0.0), (x, y1, z))
        write_facet(f, (-1.0, 0.0, 0.0), (x, y0, 0.0), (x, y1, z), (x, y0, z))

    for r in range(rows):
        z = H[r][cols - 1]
        y0 = (rows - 1 - r) * module_size
        y1 = y0 + module_size
        x = width
        write_facet(f, (1.0, 0.0, 0.0), (x, y0, 0.0), (x, y1, z), (x, y1, 0.0))
        write_facet(f, (1.0, 0.0, 0.0), (x, y0, 0.0), (x, y0, z), (x, y1, z))

    for c in range(cols):
        z = H[rows - 1][c]
        x0 = c * module_size
        x1 = x0 + module_size
        y = 0.0
        write_facet(f, (0.0, -1.0, 0.0), (x0, y, 0.0), (x1, y, 0.0), (x1, y, z))
        write_facet(f, (0.0, -1.0, 0.0), (x0, y, 0.0), (x1, y, z), (x0, y, z))

    for c in range(cols):
        z = H[0][c]
        x0 = c * module_size
        x1 = x0 + module_size
        y = height
        write_facet(f, (0.0, 1.0, 0.0), (x1, y, 0.0), (x0, y, 0.0), (x1, y, z))
        write_facet(f, (0.0, 1.0, 0.0), (x1, y, z), (x0, y, 0.0), (x0, y, z))

    f.write("endsolid qr_base\n")


qr_bottom = base_thickness - module_height
qr_top = base_thickness

with open("video_qr_code_example.stl", "w", encoding="utf-8") as f:
    f.write("solid qr_code\n")
    for r, row in enumerate(matrix):
        for c, val in enumerate(row):
            if not val:
                continue
            x0 = c * module_size
            x1 = x0 + module_size
            y0 = (rows - 1 - r) * module_size
            y1 = y0 + module_size
            write_box(f, x0, y0, qr_bottom, x1, y1, qr_top)
    f.write("endsolid qr_code\n")
