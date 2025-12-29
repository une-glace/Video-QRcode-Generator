import qrcode
import qrcode.image.svg

url = "http://xhslink.com/o/4QCersWbWgk"

factory = qrcode.image.svg.SvgPathImage

img = qrcode.make(
    url,
    image_factory=factory,
    box_size=10,
    border=4,
)
img.save("video_qr_example.svg")

