import os
import cv2
import numpy as np
from PIL import Image, ImageOps


import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# =====================================================
# CONFIGURATION
# =====================================================

INPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_backup"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\picture_composite"
MODEL_PATH = "face_landmarker.task" 

IMAGE_SIZE = 512

SUPPORTED_FORMATS = (
    ".jpg", ".jpeg", ".png",
    ".webp", ".bmp"
)

# Target facial landmark positions.
TARGET_POINTS = np.array([
    [180, 190],  # Left eye center
    [332, 190],  # Right eye center
    [256, 270],  # Nose tip
    [210, 340],  # Left mouth corner
    [302, 340]   # Right mouth corner
], dtype=np.float32)



def create_landmarker():
    base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        num_faces=2,
        min_face_detection_confidence=0.6,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=False,
        running_mode=vision.RunningMode.IMAGE
    )
    return vision.FaceLandmarker.create_from_options(options)


# =====================================================
# LOAD IMAGE
# =====================================================

def load_image(filepath):
    with Image.open(filepath) as img:
        img = ImageOps.exif_transpose(img)
        img = img.convert("RGB")
        return np.array(img)


# =====================================================
# EXTRACT FIVE FACIAL LANDMARKS
# =====================================================

def extract_landmarks(image, landmarker):
    height, width = image.shape[:2]

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image
    )

    results = landmarker.detect(mp_image)

    if not results.face_landmarks:
        return None

    if len(results.face_landmarks) != 1:
        print("Skipping image with multiple faces")
        return None

    face = results.face_landmarks[0]

    def point(index):
        landmark = face[index]
        return [
            landmark.x * width,
            landmark.y * height
        ]

    left_eye = np.mean([point(33), point(133)], axis=0)
    right_eye = np.mean([point(362), point(263)], axis=0)
    nose = point(1)
    left_mouth = point(61)
    right_mouth = point(291)

    landmarks = np.array([
        left_eye, right_eye, nose, left_mouth, right_mouth
    ], dtype=np.float32)

    return landmarks


# =====================================================
# ALIGN FACE
# =====================================================

def align_face(image, landmarks):
    matrix, inliers = cv2.estimateAffinePartial2D(
        landmarks,
        TARGET_POINTS,
        method=cv2.LMEDS
    )
    if matrix is None:
        return None
    aligned = cv2.warpAffine(
        image, matrix,
        (IMAGE_SIZE, IMAGE_SIZE),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT
    )
    return aligned


# =====================================================
# CREATE FACE MASK
# =====================================================

def create_face_mask():
    mask = np.zeros((IMAGE_SIZE, IMAGE_SIZE), dtype=np.float32)
    cv2.ellipse(mask, (256, 270), (172, 225), 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (51, 51), 0)
    return mask


# =====================================================
# PROCESS ALL PHOTOGRAPHS
# =====================================================

def collect_aligned_faces():
    faces = []
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # landmarker
    landmarker = create_landmarker()

    for root, dirs, files in os.walk(INPUT_FOLDER):
        dirs[:] = [
            d for d in dirs
            if os.path.abspath(os.path.join(root, d)) != os.path.abspath(OUTPUT_FOLDER)
        ]

        for filename in files:
            if not filename.lower().endswith(SUPPORTED_FORMATS):
                continue

            filepath = os.path.join(root, filename)

            try:
                image = load_image(filepath)
                landmarks = extract_landmarks(image, landmarker)

                if landmarks is None:
                    print("[SKIP]", filename)
                    continue

                aligned = align_face(image, landmarks)
                if aligned is None:
                    print("[SKIP]", filename)
                    continue

                faces.append(aligned)
                print("[OK]", filename)

            except Exception as e:
                print("[ERROR]", filename, str(e))

    # 释放资源
    landmarker.close()
    return faces


# =====================================================
# GENERATE COMPOSITE
# =====================================================

def generate_composite(faces):
    if len(faces) == 0:
        raise ValueError("No usable faces were detected.")

    mask = create_face_mask()
    accumulator = np.zeros((IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.float64)
    total_weight = np.zeros((IMAGE_SIZE, IMAGE_SIZE), dtype=np.float64)

    for face in faces:
        face_float = face.astype(np.float64)
        accumulator += (face_float * mask[:, :, None])
        total_weight += mask

    composite = np.zeros_like(accumulator)
    valid = total_weight > 1e-6
    composite[valid] = (accumulator[valid] / total_weight[valid, None])
    composite[~valid] = 255
    composite = np.clip(composite, 0, 255).astype(np.uint8)

    return composite


# =====================================================
# MAIN
# =====================================================

def main():
    print("Starting facial image analysis...")

    faces = collect_aligned_faces()
    print("\nUsable photographs:", len(faces))

    if len(faces) < 2:
        print("Please provide at least two usable photos.")
        return

    composite = generate_composite(faces)

    output_path = os.path.join(OUTPUT_FOLDER, "fictional_composite.jpg")
    Image.fromarray(composite).save(output_path, quality=95)

    print("\n================================")
    print("COMPOSITE GENERATED SUCCESSFULLY")
    print("================================")
    print("Images used:", len(faces))
    print("Saved to:", output_path)


if __name__ == "__main__":
    main()