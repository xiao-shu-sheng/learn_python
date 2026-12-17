import cv2
import numpy as np

img = cv2.imread("/mnt/data/04.jpg")

# Create mask for the bottom-right logo
mask = np.zeros(img.shape[:2], dtype=np.uint8)

x1, y1, x2, y2 = 979, 1343, 1052, 1415
radius = 13

cv2.rectangle(mask, (x1+radius, y1),
              (x2-radius, y2), 255, -1)
cv2.rectangle(mask, (x1, y1+radius),
              (x2, y2-radius), 255, -1)

for cx, cy in [
  (x1+radius, y1+radius),
  (x2-radius, y1+radius),
  (x1+radius, y2-radius),
  (x2-radius, y2-radius)
]:
  cv2.circle(mask, (cx, cy), radius, 255, -1)

# Expand mask slightly
mask = cv2.dilate(
  mask, np.ones((3, 3), np.uint8), iterations=1
)

# Remove logo and reconstruct background
result = cv2.inpaint(
  img, mask, 9, cv2.INPAINT_TELEA
)

cv2.imwrite("/mnt/data/04_no_tag.jpg", result)