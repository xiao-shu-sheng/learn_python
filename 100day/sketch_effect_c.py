import cv2
import numpy as np
import os
from PIL import Image, ImageOps

# ========== CONFIGURATION ==========
INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_backup_sketch_c"

SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

# ===================================

def create_paper_texture(shape):
    """生成带方向性的纸张底纹（模拟真实素描纸）"""
    h, w = shape
    noise = np.random.randn(h, w).astype(np.float32)
    noise = cv2.GaussianBlur(noise, (3, 3), 0.5)
    noise = (noise - noise.min()) / (noise.max() - noise.min())
    paper = (noise * 25 + 230).astype(np.uint8)
    return paper

def create_hatching_texture(shape):
    """生成方向性排线纹理（模拟铅笔排线）"""
    h, w = shape
    noise = np.random.randn(h, w).astype(np.float32) * 1.5
    kernel = np.array([
        [-1, 0, 0],
        [0, 0, 0],
        [0, 0, 1]
    ], dtype=np.float32)
    hatch = cv2.filter2D(noise, -1, kernel)
    hatch = np.clip(hatch, 0, 255)
    hatching_pattern = (hatch * 0.3 + 200).astype(np.uint8)
    return hatching_pattern

def create_sketch(image):
    # 1. 转灰度（如果输入有透明通道，确保转为三通道再转灰度）
    if image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 2. 多频段光影提取
    low_freq = cv2.GaussianBlur(gray, (41, 41), 0)
    mid_freq = cv2.GaussianBlur(gray, (15, 15), 0)
    
    # 3. 颜色减淡（Color Dodge）
    inv_mid = 255 - mid_freq
    dodge = cv2.divide(gray, inv_mid, scale=255)
    
    # 4. 局部对比度增强
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    sketch = clahe.apply(dodge)
    
    # 5. 阴影还原
    shadow_mask = (low_freq < 100).astype(np.float32)
    shadow_mask = cv2.GaussianBlur(shadow_mask, (21, 21), 0)
    
    # 6. 排线叠加
    hatching = create_hatching_texture(sketch.shape)
    sketch_hatched = cv2.multiply(
        sketch.astype(np.float32), 
        (hatching / 255.0).astype(np.float32)
    ).astype(np.uint8)
    
    # --- 关键修复 ---
    # 不再扩展维度，直接使用二维掩码进行混合
    # 使用 cv2.addWeighted 配合掩码来混合，避免维度问题
    sketch_final = np.where(shadow_mask > 0.5, sketch_hatched, sketch).astype(np.uint8)
    
    # 7. 叠加纸张纹理
    paper = create_paper_texture(sketch_final.shape)
    sketch_final = cv2.multiply(
        sketch_final.astype(np.float32),
        (paper / 255.0).astype(np.float32)
    ).astype(np.uint8)
    
    # 8. 边缘锐化
    sharpen = cv2.GaussianBlur(sketch_final, (0, 0), 2)
    sketch_final = cv2.addWeighted(sketch_final, 1.5, sharpen, -0.5, 0)
    
    return sketch_final

def process_image(filepath):
    filename = os.path.basename(filepath)
    try:
        with Image.open(filepath) as pil_img:
            # 核心修复：强制转换模式为 RGB，防止 RGBA 导致通道异常
            pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
            rgb = np.array(pil_img)
        
        # 确保是3通道
        if len(rgb.shape) == 2:
            rgb = cv2.cvtColor(rgb, cv2.COLOR_GRAY2RGB)
        elif rgb.shape[2] == 4:
            rgb = cv2.cvtColor(rgb, cv2.COLOR_RGBA2RGB)
            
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