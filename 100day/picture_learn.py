
import cv2
import numpy as np
import os


class ImageEnhancer:

    def __init__(
        self,
        scale=2,
        denoise=3,
        contrast=1.6,
        sharpen=0.8
    ):
        self.scale = scale
        self.denoise = denoise
        self.contrast = contrast
        self.sharpen = sharpen

    # 支持中文路径读取
    def read_image(self, path):
        data = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)

        if img is None:
            raise ValueError("图片读取失败：" + path)

        return img

    # 支持中文路径保存
    def save_image(self, path, img):
        ext = os.path.splitext(path)[1]
        if not ext:
            ext = ".png"

        success, buffer = cv2.imencode(ext, img)

        if success:
            buffer.tofile(path)

    # 图片放大
    def upscale(self, img):
        h, w = img.shape[:2]

        return cv2.resize(
            img,
            (w * self.scale, h * self.scale),
            interpolation=cv2.INTER_LANCZOS4
        )

    # 彩色降噪
    def denoise_image(self, img):
        return cv2.fastNlMeansDenoisingColored(
            img,
            None,
            self.denoise,
            self.denoise,
            7,
            21
        )

    # 局部对比度增强
    def contrast_enhance(self, img):

        lab = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2LAB
        )

        l, a, b = cv2.split(lab)

        clahe = cv2.createCLAHE(
            clipLimit=self.contrast,
            tileGridSize=(8, 8)
        )

        l = clahe.apply(l)

        result = cv2.merge((l, a, b))

        return cv2.cvtColor(
            result,
            cv2.COLOR_LAB2BGR
        )

    # Unsharp Mask 锐化
    def sharpen_image(self, img):

        blurred = cv2.GaussianBlur(
            img,
            (0, 0),
            sigmaX=1.2
        )

        result = cv2.addWeighted(
            img,
            1 + self.sharpen,
            blurred,
            -self.sharpen,
            0
        )

        return np.clip(
            result, 0, 255
        ).astype(np.uint8)

    # 完整处理流程
    def process(self, input_path, output_path):

        print("开始处理图片...")

        original = self.read_image(input_path)

        # 1. 放大
        img = self.upscale(original)

        # 2. 降噪
        img = self.denoise_image(img)

        # 3. 对比度增强
        img = self.contrast_enhance(img)

        # 4. 锐化
        img = self.sharpen_image(img)

        # 5. 保存
        self.save_image(output_path, img)

        print("处理完成！")
        print("输出位置：", output_path)

        return img


def batch_process(
    input_dir,
    output_dir
):
    """批量处理文件夹中的图片"""

    os.makedirs(output_dir, exist_ok=True)

    enhancer = ImageEnhancer(
        scale=2,
        denoise=3,
        contrast=1.6,
        sharpen=0.8
    )

    extensions = (
        ".jpg", ".jpeg", ".png", ".bmp", ".webp"
    )

    for filename in os.listdir(input_dir):

        if filename.lower().endswith(extensions):

            input_path = os.path.join(
                input_dir, filename
            )

            name = os.path.splitext(filename)[0]

            output_path = os.path.join(
                output_dir, name + "_clear.png"
            )

            try:
                enhancer.process(
                    input_path,
                    output_path
                )

            except Exception as e:
                print("处理失败：", filename, e)


if __name__ == "__main__":

    # 单张图片处理
    enhancer = ImageEnhancer(
        scale=2,
        denoise=3,
        contrast=1.6,
        sharpen=0.8
    )

    enhancer.process(
        "input.jpg",
        "output_clear.png"
    )

    # 批量处理时，取消下面两行注释
    # batch_process("input_images", "output_images")
