import cv2
import numpy as np
import os
from PIL import Image, ImageOps

# ========== CONFIGURATION ==========
INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_backup_sketch"

# 素描风格参数
BLUR_SIZE = 21         # 大核模糊，提取明暗光影
SMOOTH_SIZE = 5        # 小核模糊，平滑细节
CLAHE_CLIP = 2.5       # 局部对比度，越大越有炭笔画阴影感
NOISE_STRENGTH = 12    # 纸面排线纹理强度

SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

# ===================================

def create_sketch(image):
    # 1. 转灰度
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 2. 颜色减淡 (Color Dodge) 提取基础素描
    # 使用中等大小的模糊，保留面容的光影，同时提取边缘细节
    blur = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)
    inv_blur = 255 - blur
    sketch = cv2.divide(gray, inv_blur, scale=255)
    
    # 3. 局部对比度增强 (模拟手绘明暗交界线)
    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=(8, 8))
    sketch = clahe.apply(sketch)
    
    # 4. 阴影压实与高光柔化（避免出现死白的幽灵感）
    # 将直方图往暗部推一点，让黑更黑，但背景不脏
    sketch = cv2.convertScaleAbs(sketch, alpha=1.15, beta=-10)
    
    # 5. 模拟铅笔排线纹理（核心步骤）
    # 使用高频噪声 + 定向滤波，模拟铅笔在纸上划过的颗粒感
    noise = np.random.normal(0, NOISE_STRENGTH, sketch.shape).astype(np.float32)
    # 叠加纹理
    sketch_textured = np.clip(sketch.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    
    # 6. 再次平滑一下纹理，让它看起来像纸张上的颗粒，而不是数码噪点
    sketch_textured = cv2.GaussianBlur(sketch_textured, (SMOOTH_SIZE, SMOOTH_SIZE), 0)
    
    return sketch_textured

def process_image(filepath):
    filename = os.path.basename(filepath)
    try:
        with Image.open(filepath) as pil_img:
            pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
            rgb = np.array(pil_img)
        
        image = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        sketch = create_sketch(image)
        
        relative_path = os.path.relpath(filepath, INPUT_FOLDER)
        output_path = os.path.join(OUTPUT_FOLDER, relative_path)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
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
        dirs[:] = [d for d in dirs if os.path.abspath(os.path.join(root, d)) != os.path.abspath(OUTPUT_FOLDER)]
        for filename in files:
            if filename.lower().endswith(SUPPORTED_FORMATS):
                filepath = os.path.join(root, filename)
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