import cv2
import numpy as np
import os
from PIL import Image, ImageOps

# ========== CONFIGURATION ==========
INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_backup_sketch_b"

SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

# ===================================

def create_sketch(image):
    # 1. 转灰度
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 2. 对数变换，压暗高光，提升阴影（消除大块白斑）
    gray_log = np.log1p(gray.astype(np.float32))
    gray_log = cv2.normalize(gray_log, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    
    # 3. 利用双边滤波保留边缘，同时提取素描感
    # 注意 sigmaColor 和 sigmaSpace 要调大，否则只会得到边缘
    smooth = cv2.bilateralFilter(gray_log, 9, 75, 75)
    
    # 4. 边缘增强 (Unsharp Mask)
    blur = cv2.GaussianBlur(smooth, (0, 0), 3)
    unsharp = cv2.addWeighted(smooth, 1.8, blur, -0.8, 0)
    
    # 5. 转换回 0-255 范围
    unsharp = np.clip(unsharp, 0, 255).astype(np.uint8)
    
    # 6. 使用 CLAHE 增强局部对比度（让衣服褶皱、头发丝清晰）
    clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))
    sketch = clahe.apply(unsharp)
    
    # 7. 最终颜色减淡，模拟铅笔在纸上摩擦的效果
    # 用原图的低频阴影来模拟纸的底色
    low_freq = cv2.GaussianBlur(gray, (31, 31), 0)
    sketch = cv2.divide(sketch, 255 - low_freq, scale=255)
    
    # 8. 提升暗部纯度，让衣服、轮廓变黑
    sketch = cv2.convertScaleAbs(sketch, alpha=1.3, beta=-15)
    
    return sketch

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