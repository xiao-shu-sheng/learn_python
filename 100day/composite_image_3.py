
import os
import glob
import cv2
import numpy as np
import mediapipe as mp

from scipy.spatial import Delaunay
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ==================================================
# CONFIGURATION
# ==================================================

INPUT_FOLDER = r"C:\Users\linearx\Downloads\girl"
OUTPUT_FOLDER = r"C:\Users\linearx\Downloads\girl_composite"
MODEL_PATH = "face_landmarker.task"

IMAGE_SIZE = 512
MARGIN = 65

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ==================================================
# INITIALIZE MEDIAPIPE
# ==================================================

options = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=vision.RunningMode.IMAGE,
    num_faces=1,
    min_face_detection_confidence=0.6,
    min_face_presence_confidence=0.6
)

landmarker = vision.FaceLandmarker.create_from_options(options)


# ==================================================
# DETECT FACIAL LANDMARKS
# ==================================================

def detect_face(image):

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = landmarker.detect(mp_image)

    if not result.face_landmarks:
        return None

    if len(result.face_landmarks) != 1:
        return None

    h, w = image.shape[:2]

    points = np.array([
        [lm.x * w, lm.y * h]
        for lm in result.face_landmarks[0]
    ], dtype=np.float32)

    return points


# ==================================================
# NORMALIZE LANDMARK POSITIONS
# ==================================================

def normalize_landmarks(points):

    min_xy = points.min(axis=0)
    max_xy = points.max(axis=0)

    center = (min_xy + max_xy) / 2

    face_width = max_xy[0] - min_xy[0]
    face_height = max_xy[1] - min_xy[1]

    if face_width < 1 or face_height < 1:
        return None

    available = IMAGE_SIZE - 2 * MARGIN

    scale = min(
        available / face_width,
        available / face_height
    )

    normalized = (points - center) * scale

    normalized += np.array(
        [IMAGE_SIZE / 2, IMAGE_SIZE / 2],
        dtype=np.float32
    )

    return normalized.astype(np.float32)


# ==================================================
# PIECEWISE AFFINE WARPING
# ==================================================

def warp_mesh(
    image,
    source_points,
    target_points,
    triangles,
    output_size
):

    output = np.zeros(
        (output_size, output_size, 3),
        dtype=np.float32
    )

    for triangle in triangles:

        indices = triangle

        src_triangle = source_points[indices]
        dst_triangle = target_points[indices]

        sx, sy, sw, sh = cv2.boundingRect(
            np.float32([src_triangle])
        )

        dx, dy, dw, dh = cv2.boundingRect(
            np.float32([dst_triangle])
        )

        if min(sw, sh, dw, dh) <= 0:
            continue

        # Clip source rectangle
        sx0 = max(0, sx)
        sy0 = max(0, sy)
        sx1 = min(image.shape[1], sx + sw)
        sy1 = min(image.shape[0], sy + sh)

        # Clip destination rectangle
        dx0 = max(0, dx)
        dy0 = max(0, dy)
        dx1 = min(output_size, dx + dw)
        dy1 = min(output_size, dy + dh)

        if (
            sx1 <= sx0 or sy1 <= sy0
            or dx1 <= dx0 or dy1 <= dy0
        ):
            continue

        source_crop = image[sy0:sy1, sx0:sx1]

        src_local = src_triangle - [sx0, sy0]
        dst_local = dst_triangle - [dx0, dy0]

        transform = cv2.getAffineTransform(
            np.float32(src_local),
            np.float32(dst_local)
        )

        warped = cv2.warpAffine(
            source_crop,
            transform,
            (dx1 - dx0, dy1 - dy0),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT_101
        )

        mask = np.zeros(
            (dy1 - dy0, dx1 - dx0),
            dtype=np.float32
        )

        local_triangle = np.int32(dst_local)

        cv2.fillConvexPoly(
            mask,
            local_triangle,
            1.0
        )

        region = output[
            dy0:dy1,
            dx0:dx1
        ]

        region[:] = (
            region * (1 - mask[:, :, None])
            + warped.astype(np.float32)
            * mask[:, :, None]
        )

    return output


# ==================================================
# LOAD AND PROCESS PHOTOS
# ==================================================

image_paths = []

for extension in (
    "*.jpg",
    "*.jpeg",
    "*.png",
    "*.webp"
):

    image_paths.extend(
        glob.glob(
            os.path.join(INPUT_FOLDER, extension)
        )
    )

image_paths = sorted(image_paths)

images = []
original_landmarks = []
normalized_landmarks = []

for path in image_paths:

    image = cv2.imread(path)

    if image is None:
        print("Cannot read:", path)
        continue

    points = detect_face(image)

    if points is None:
        print("No single detectable face:", path)
        continue

    normalized = normalize_landmarks(points)

    if normalized is None:
        continue

    images.append(image)
    original_landmarks.append(points)
    normalized_landmarks.append(normalized)

    print("Processed:", os.path.basename(path))


if len(images) < 2:

    landmarker.close()

    raise RuntimeError(
        "At least two usable single-face photos are required."
    )


# ==================================================
# CALCULATE AVERAGE FACE GEOMETRY
# ==================================================

mean_shape = np.mean(
    np.stack(normalized_landmarks),
    axis=0
).astype(np.float32)


# ==================================================
# CREATE DELAUNAY TRIANGULATION
# ==================================================

subdivision = Delaunay(mean_shape)

triangles = subdivision.simplices


# ==================================================
# ALIGN ALL FACES
# ==================================================

aligned_faces = []

for index, (image, points) in enumerate(
    zip(images, original_landmarks)
):

    print(
        "Aligning face:",
        index + 1,
        "/",
        len(images)
    )

    warped = warp_mesh(
        image,
        points,
        mean_shape,
        triangles,
        IMAGE_SIZE
    )

    aligned_faces.append(warped)


# ==================================================
# CALCULATE AVERAGE FACE PIXELS
# ==================================================

aligned_faces = np.stack(
    aligned_faces
)

average_face = np.mean(
    aligned_faces,
    axis=0
)

average_face = np.clip(
    average_face,
    0,
    255
).astype(np.uint8)


# ==================================================
# CREATE NEW BACKGROUND
# ==================================================

canvas_size = IMAGE_SIZE

y, x = np.mgrid[
    0:canvas_size,
    0:canvas_size
]

center_x = canvas_size / 2
center_y = canvas_size / 2

distance = np.sqrt(
    ((x - center_x) / canvas_size) ** 2
    + ((y - center_y) / canvas_size) ** 2
)

brightness = np.clip(
    248 - distance * 65,
    220,
    248
).astype(np.uint8)

background = np.dstack([
    brightness,
    brightness,
    brightness
])


# ==================================================
# CREATE FACE MASK
# ==================================================

mask = np.zeros(
    (canvas_size, canvas_size),
    dtype=np.uint8
)

hull = cv2.convexHull(
    mean_shape.astype(np.int32)
)

cv2.fillConvexPoly(
    mask,
    hull,
    255
)

# Feather boundary
mask = cv2.GaussianBlur(
    mask,
    (31, 31),
    0
)

alpha = (
    mask.astype(np.float32) / 255.0
)

alpha = alpha[:, :, None]


# ==================================================
# SYNTHESIZE NEW COMPOSITE
# ==================================================

final_image = (
    average_face.astype(np.float32) * alpha
    + background.astype(np.float32)
    * (1 - alpha)
)

final_image = np.clip(
    final_image,
    0,
    255
).astype(np.uint8)


# ==================================================
# IMPROVE IMAGE CONTRAST
# ==================================================

lab = cv2.cvtColor(
    final_image,
    cv2.COLOR_BGR2LAB
)

l, a, b = cv2.split(lab)

clahe = cv2.createCLAHE(
    clipLimit=1.5,
    tileGridSize=(8, 8)
)

l = clahe.apply(l)

final_image = cv2.cvtColor(
    cv2.merge([l, a, b]),
    cv2.COLOR_LAB2BGR
)


# ==================================================
# SAVE FINAL IMAGE
# ==================================================

output_path = os.path.join(
    OUTPUT_FOLDER,
    "synthesized_composite.jpg"
)

cv2.imwrite(
    output_path,
    final_image,
    [cv2.IMWRITE_JPEG_QUALITY, 95]
)

# Also save the raw average face for comparison
cv2.imwrite(
    os.path.join(
        OUTPUT_FOLDER,
        "average_face_raw.jpg"
    ),
    average_face
)

print("\n================================")
print("COMPOSITE GENERATION COMPLETED")
print("================================")
print("Number of photos:", len(images))
print("Output:", output_path)

landmarker.close()
