# GradiRoad

> Computer Vision project for **road structure detection** using **intensity gradients**, **edge detection**, and **lane analysis** based on synthetic KITTI-style road imagery.

---

## 📌 Overview

This project implements a complete computer vision pipeline for detecting and analyzing road structures using:

- Gradient-based edge analysis
- Lane marking detection
- ROI extraction
- Surface intensity analysis
- Statistical evaluation
- Automated PDF report generation

The system uses synthetic KITTI-style road images and applies multiple gradient operators such as Sobel, Scharr, Prewitt, and Laplacian of Gaussian (LoG).

---

## ✨ Features

### `road_gradient_detection.py`

Main computer vision pipeline that performs:

- Synthetic KITTI-style road image generation
- Preprocessing (grayscale, blur, normalization)
- Gradient computation:
  - Sobel
  - Scharr
  - Prewitt
  - Laplacian of Gaussian (LoG)
- Multi-threshold Canny edge detection
- ROI (Region of Interest) extraction
- Lane marking detection using:
  - Adaptive Threshold
  - Morphological Operations
  - Hough Line Transform
- Surface intensity statistical analysis
- Visualization and evaluation plots

---

### `generate_report.py`

Automated PDF report generator using ReportLab.

Generates:
- Cover page
- Table of contents
- Theory & methodology sections
- Visualizations from processing stages
- Evaluation metrics
- Statistical analysis
- Final formatted academic-style PDF report

---

# 📂 Project Structure

```text
GradiRoad/
│
├── road_gradient_detection.py
├── generate_report.py
├── figures/
│   ├── preproc_0.png
│   ├── gradient_0.png
│   ├── canny_roi_0.png
│   ├── lanes_0.png
│   ├── surface_0.png
│   └── ...
│
├── Laporan_Gradien_Intensitas_Deteksi_Jalan.pdf
└── README.md
```

---

# ⚙️ Installation

## 1. Install Python

Download Python:
https://www.python.org/downloads/

During installation:
- ✅ Check `Add Python to PATH`

---

## 2. Install Dependencies

Open CMD or PowerShell:

```bash
pip install opencv-python-headless numpy matplotlib scikit-image reportlab pillow
```

---

# ▶️ How to Run

## Run Main Detection Pipeline

```bash
py road_gradient_detection.py
```

This will:
- Generate synthetic KITTI-style images
- Run full computer vision pipeline
- Generate visualizations inside `/figures`

---

## Generate PDF Report

```bash
py generate_report.py
```

Output:

```text
Laporan_Gradien_Intensitas_Deteksi_Jalan.pdf
```

---

# 🧠 Processing Pipeline

## 1. Preprocessing
- RGB → Grayscale
- Gaussian Blur
- Intensity Normalization

## 2. Gradient Analysis
Implemented operators:
- Sobel
- Scharr
- Prewitt
- Laplacian of Gaussian

## 3. Edge Detection
- Multi-threshold Canny Edge Detection

## 4. ROI Extraction
- Trapezoidal road masking

## 5. Lane Detection
- Adaptive Thresholding
- Morphological Filtering
- Hough Line Transform

## 6. Surface Intensity Analysis
- Mean intensity profile
- Standard deviation
- Skewness analysis
- Histogram equalization

## 7. Evaluation
- Gradient statistics
- SNR analysis
- Hough line statistics
- Multi-image comparison

---

# 📊 Technologies Used

- Python 3
- OpenCV
- NumPy
- Matplotlib
- scikit-image
- ReportLab

---

# 📷 Example Outputs

Generated visualizations include:
- Gradient maps
- Edge maps
- Lane overlays
- Surface intensity heatmaps
- Evaluation dashboards

---

# 🎯 Academic Focus

This project was developed for:
- Computer Vision
- Surface Intensity Analysis
- Gradient-based Feature Detection
- Road Structure Understanding
- Autonomous Vehicle Vision Systems

---

# 👨‍💻 Author

Sindunata  
Computer Vision Project — Mercu Buana University

---

# 📄 License

This project is intended for educational and research purposes.
