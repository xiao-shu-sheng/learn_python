
import cv2
import numpy as np
import os
from PIL import Image, ImageOps

# ========== CONFIGURATION ==========

INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_backup_sketch"

# Gaussian Blur settings
BLUR_KERNEL = 51  # 越小细节越多，建议 15~31，必须奇数
BLUR_SIGMA = 0

# Contrast adjustment
CONTRAST = 1  # 1.0~2.0，越大线条越黑越硬
BRIGHTNESS = 0  # -20~20，轻微提亮

# 新增：后处理增强
APPLY_TEXTURE = True    # 叠加纸张纹理
GAMMA = 0.9             # <1 变亮，>1 变暗，让中间调更丰富

# Output format
SUPPORTED_FORMATS = (
    ".jpg", ".jpeg", ".png", ".webp", ".bmp"
)

# ===================================


def create_pencil_sketch(image):

    # 1. Convert to grayscale
    gray = cv2.cvtColor(
        image, cv2.COLOR_BGR2GRAY
    )

    # 2. Invert grayscale
    inverted = 255 - gray

    # 3. Gaussian Blur
    blurred = cv2.GaussianBlur(
        inverted,
        (BLUR_KERNEL, BLUR_KERNEL),
        BLUR_SIGMA
    )

    # 4. Invert blurred image
    inverted_blur = 255 - blurred

    # 5. Color Dodge blending
    sketch = cv2.divide(
        gray,
        inverted_blur,
        scale=255
    )

    # 6. Adjust contrast and brightness
    sketch = cv2.convertScaleAbs(
        sketch,
        alpha=CONTRAST,
        beta=BRIGHTNESS
    )

    # 7. Gamma 校正，增强中间调层次
    sketch = np.power(sketch / 255.0, GAMMA) * 255
    sketch = np.clip(sketch, 0, 255).astype(np.uint8)

    # 8. 自适应对比度（CLAHE），让暗部细节更丰富
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    sketch = clahe.apply(sketch)

    return sketch


def process_image(filepath):

    filename = os.path.basename(filepath)

    try:
        # Read image and correct orientation
        with Image.open(filepath) as pil_img:
            pil_img = ImageOps.exif_transpose(pil_img)
            pil_img = pil_img.convert("RGB")
            rgb = np.array(pil_img)

        # RGB to BGR
        image = cv2.cvtColor(
            rgb,
            cv2.COLOR_RGB2BGR
        )

        # Generate sketch
        sketch = create_pencil_sketch(image)

        # Preserve directory structure
        relative_path = os.path.relpath(
            filepath,
            INPUT_FOLDER
        )

        output_path = os.path.join(
            OUTPUT_FOLDER,
            relative_path
        )

        os.makedirs(
            os.path.dirname(output_path),
            exist_ok=True
        )

        # Save result
        output = Image.fromarray(sketch)

        ext = os.path.splitext(filename)[1].lower()

        if ext in (".jpg", ".jpeg"):
            output.save(output_path, quality=95)

        elif ext == ".png":
            output.save(output_path)

        elif ext == ".webp":
            output.save(output_path, quality=95)

        elif ext == ".bmp":
            output.save(output_path, format="BMP")

        print("[SUCCESS]", filename)

        return True

    except Exception as e:
        print("[ERROR]", filename, str(e))
        return False


def main():

    count = 0
    failed = 0

    for root, dirs, files in os.walk(INPUT_FOLDER):

        # Avoid processing the output folder
        dirs[:] = [
            d for d in dirs
            if os.path.abspath(os.path.join(root, d))
            != os.path.abspath(OUTPUT_FOLDER)
        ]

        for filename in files:

            if filename.lower().endswith(
                SUPPORTED_FORMATS
            ):

                filepath = os.path.join(
                    root, filename
                )

                if process_image(filepath):
                    count += 1
                else:
                    failed += 1

    print("\n========== FINISHED ==========")
    print("Successful:", count)
    print("Failed:", failed)
    print("Output:", OUTPUT_FOLDER)


if __name__ == "__main__":
    main()
