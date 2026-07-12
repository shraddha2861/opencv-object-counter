# Multi-Object Counter using Python & OpenCV

A computer vision-driven object detection and inventory counting pipeline built with Python, OpenCV, and VS Code. This project applies traditional image processing techniques to isolate, filter, and accurately count objects of varying shapes, colors, and textures on challenging surfaces without relying on heavy machine learning models.

## 🚀 Key Features & Architectural Iterations
* **Local Adaptive Gaussian Thresholding:** Dynamically adjusts to changing surface lighting, harsh shadows, and ambient reflections, outperforming global thresholds.
* **Topological Hierarchy Filtering (`RETR_TREE`):** Implemented contour tree navigation to programmatically ignore internal child sub-features (e.g., product labels inside a bottle or patterns on a currency note), avoiding double-counting anomalies.
* **Proportional Bounding-Box Heuristics:** Introduced custom spatial collision filtering to eliminate overlapping duplicate boxes caused by thick 3D shadows and ambient edge-of-frame clipping artifacts.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Core Libraries:** OpenCV (`opencv-python`), NumPy
* **IDE:** Visual Studio Code

## 🎯 How It Works (The Image Pipeline)
1. **Grayscale Conversion & Gaussian Blur:** Reduces high-frequency background noise (like wood grain structures).
2. **Adaptive Thresholding:** Binarizes local pixels to cleanly isolate geometric silhouettes.
3. **Morphological Closing/Opening:** Fuses fragmented contours together (e.g., split pen caps or white product boundaries).
4. **Hierarchy Array Querying:** Validates outer-level geometry silhouettes while cleanly truncating internal noise patterns.
