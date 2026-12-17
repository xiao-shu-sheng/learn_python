
import cv2
import numpy as np
import os
import shutil
import tempfile
from PIL import Image, ImageOps

# ========== CONFIGURATION ==========

# Folder containing your pictures
INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture"

# Backup folder for original pictures
BACKUP_FOLDER = r"C:\Users\linearx\Downloads\picture_backup"

# Logo coordinates from the 1080 x 1440 reference image
BASE_W, BASE_H = 1080, 1440

X1, Y1 = 979, 1343
X2, Y2 = 1052, 1415
RADIUS = 13

SUPPORTED_FORMATS = (
    ".jpg", ".jpeg", ".png", ".webp", ".bmp"
)

# ===================================


def remove_logo(image):
    height, width = image.shape[:2]

    # Scale logo coordinates for different image sizes
    sx = width / BASE_W
    sy = height / BASE_H

    x1 = int(X1 * sx)
    y1 = int(Y1 * sy)
    x2 = int(X2 * sx)
    y2 = int(Y2 * sy)
    radius = max(1, int(RADIUS * min(sx, sy)))

    # Create mask
    mask = np.zeros((height, width), dtype=np.uint8)

    cv2.rectangle(
        mask, (x1 + radius, y1),
        (x2 - radius, y2), 255, -1
    )

    cv2.rectangle(
        mask, (x1, y1 + radius),
        (x2, y2 - radius), 255, -1
    )

    for cx, cy in [
        (x1 + radius, y1 + radius),
        (x2 - radius, y1 + radius),
        (x1 + radius, y2 - radius),
        (x2 - radius, y2 - radius)
    ]:
        cv2.circle(mask, (cx, cy), radius, 255, -1)

    # Expand mask slightly
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=1)

    # Remove logo
    result = cv2.inpaint(
        image,
        mask,
        9,
        cv2.INPAINT_TELEA
    )

    return result


def process_image(filepath):
    filename = os.path.basename(filepath)

    try:
        # Read image and correct EXIF orientation
        with Image.open(filepath) as pil_img:
            pil_img = ImageOps.exif_transpose(pil_img)
            pil_img = pil_img.convert("RGB")
            rgb = np.array(pil_img)

        # Convert RGB to OpenCV BGR
        image = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Remove logo
        result = remove_logo(image)

        # Create backup before replacing original
        relative_path = os.path.relpath(
            filepath, INPUT_FOLDER
        )
        backup_path = os.path.join(
            BACKUP_FOLDER, relative_path
        )

        os.makedirs(
            os.path.dirname(backup_path),
            exist_ok=True
        )

        shutil.copy2(filepath, backup_path)

        # Save temporary file, then replace original
        temp_path = filepath + ".tmp" + os.path.splitext(filepath)[1]

        result_rgb = cv2.cvtColor(
            result, cv2.COLOR_BGR2RGB
        )

        output = Image.fromarray(result_rgb)

        ext = os.path.splitext(filepath)[1].lower()

        if ext in (".jpg", ".jpeg"):
            output.save(temp_path, quality=95)
        elif ext == ".png":
            output.save(temp_path)
        elif ext == ".webp":
            output.save(temp_path, quality=95)
        elif ext == ".bmp":
            output.save(temp_path, format="BMP")

        os.replace(temp_path, filepath)

        print(f"[SUCCESS] {filename}")

    except Exception as e:
        print(f"[ERROR] {filename}: {e}")


def main():
    count = 0

    for root, dirs, files in os.walk(INPUT_FOLDER):

        # Do not process the backup folder
        dirs[:] = [
            d for d in dirs
            if os.path.abspath(
                os.path.join(root, d)
            ) != os.path.abspath(BACKUP_FOLDER)
        ]

        for filename in files:
            if filename.lower().endswith(SUPPORTED_FORMATS):

                filepath = os.path.join(root, filename)

                process_image(filepath)
                count += 1

    print("\nProcessing finished!")
    print(f"Total images processed: {count}")
    print(f"Original backups: {BACKUP_FOLDER}")


if __name__ == "__main__":
    main()
