"""
================================================================================
GRADIEN INTENSITAS UNTUK DETEKSI STRUKTUR JALAN
Materi: Intensitas Permukaan dan Gradien
Dataset: KITTI Vision Dataset (Synthetic KITTI-style images)
================================================================================
Author  : Road Detection System
Library : OpenCV, NumPy, Matplotlib, scikit-image
================================================================================
"""

import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from skimage import filters, feature, morphology, measure, exposure
from skimage.color import rgb2gray
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 0. SYNTHETIC KITTI-STYLE IMAGE GENERATOR
# ============================================================

def generate_kitti_road_image(idx=0):
    """
    Generate a realistic synthetic KITTI-style road image.
    Simulates perspective road with lane markings, shadows, and texture.
    """
    np.random.seed(42 + idx * 17)
    h, w = 375, 1242

    # --- Sky gradient ---
    img = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(int(h * 0.38)):
        t = y / (h * 0.38)
        sky_col = (
            int(135 + 80 * t),
            int(156 + 60 * t),
            int(210 - 30 * t)
        )
        img[y, :] = sky_col

    # --- Terrain / far background ---
    horizon_y = int(h * 0.38)
    for y in range(horizon_y, min(horizon_y + 25, h)):
        t = (y - horizon_y) / 25
        col = (int(80 + 40 * t), int(100 + 30 * t), int(70 + 20 * t))
        img[y, :] = col

    # --- Road surface (perspective trapezoid) ---
    road_top_left  = (int(w * 0.38), int(h * 0.40))
    road_top_right = (int(w * 0.62), int(h * 0.40))
    road_bot_left  = (0, h)
    road_bot_right = (w, h)

    road_pts = np.array([road_top_left, road_top_right,
                         road_bot_right, road_bot_left], dtype=np.int32)

    # Base asphalt colour
    road_color = (80 + idx * 5, 82 + idx * 3, 78 + idx * 2)
    cv2.fillPoly(img, [road_pts], road_color)

    # Asphalt texture (noise)
    noise = np.random.randint(-18, 18, (h, w, 3), dtype=np.int16)
    road_mask_full = np.zeros((h, w), dtype=bool)
    cv2.fillPoly(road_mask_full.view(np.uint8).reshape(h, w),
                 [road_pts], 1)
    # apply noise only on road
    road_mask_3c = np.stack([road_mask_full] * 3, axis=-1)
    img_f = img.astype(np.int16)
    img_f[road_mask_3c] += noise[road_mask_3c]
    img = np.clip(img_f, 0, 255).astype(np.uint8)

    # --- Perspective lane markings ---
    def road_x(norm_x, y):
        t = (y - h * 0.40) / (h * 0.60)
        t = max(0, min(1, t))
        left  = road_top_left[0]  + t * (road_bot_left[0]  - road_top_left[0])
        right = road_top_right[0] + t * (road_bot_right[0] - road_top_right[0])
        return int(left + norm_x * (right - left))

    # Center dashed line
    dash_len = 18
    gap_len  = 14
    y = int(h * 0.42)
    draw = True
    count = 0
    while y < h:
        if draw:
            y2 = min(y + dash_len, h)
            x1 = road_x(0.50, y)
            x2 = road_x(0.50, y2)
            thickness = max(1, int(1 + 3 * ((y - h * 0.40) / (h * 0.60))))
            cv2.line(img, (x1, y), (x2, y2), (230, 225, 200), thickness)
        y += dash_len if draw else gap_len
        draw = not draw

    # Left solid lane edge
    pts_l = np.array([[road_x(0.25, yy), yy]
                      for yy in range(int(h * 0.42), h, 3)], dtype=np.int32)
    if len(pts_l) > 1:
        cv2.polylines(img, [pts_l.reshape(-1, 1, 2)], False, (220, 215, 180), 2)

    # Right solid lane edge
    pts_r = np.array([[road_x(0.75, yy), yy]
                      for yy in range(int(h * 0.42), h, 3)], dtype=np.int32)
    if len(pts_r) > 1:
        cv2.polylines(img, [pts_r.reshape(-1, 1, 2)], False, (220, 215, 180), 2)

    # --- Shadow / lighting variation across road ---
    shadow_mask = np.zeros((h, w), dtype=np.float32)
    for i in range(3):
        sx = np.random.randint(0, w)
        for y in range(horizon_y, h):
            shadow_mask[y, max(0, sx - 60):min(w, sx + 60)] += 0.12
    shadow_mask = np.clip(shadow_mask, 0, 0.35)
    for c in range(3):
        ch = img[:, :, c].astype(np.float32)
        ch[road_mask_full] -= (shadow_mask[road_mask_full] * 80)
        img[:, :, c] = np.clip(ch, 0, 255).astype(np.uint8)

    # --- Vehicles (simple boxes) ---
    for _ in range(2 + idx % 2):
        norm_x = 0.35 + np.random.rand() * 0.30
        norm_y = 0.50 + np.random.rand() * 0.35
        cy = int(h * norm_y)
        cx = road_x(norm_x, cy)
        car_h = int(30 + 50 * (norm_y - 0.50) / 0.35)
        car_w = int(car_h * 2.0)
        car_color = tuple(int(x) for x in np.random.randint(40, 200, 3).tolist())
        cv2.rectangle(img, (cx - car_w//2, cy - car_h),
                      (cx + car_w//2, cy), car_color, -1)
        cv2.rectangle(img, (cx - car_w//2, cy - car_h),
                      (cx + car_w//2, cy), (0, 0, 0), 1)

    return img


def load_or_generate_images(n=3):
    """Generate n synthetic KITTI-style road images."""
    images = []
    for i in range(n):
        img = generate_kitti_road_image(idx=i)
        images.append(img)
    print(f"[INFO] Generated {n} synthetic KITTI-style road images ({images[0].shape})")
    return images


# ============================================================
# 1. PREPROCESSING
# ============================================================

def preprocess_image(img_bgr):
    """Convert BGR → grayscale → denoise → normalize."""
    gray  = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    blur  = cv2.GaussianBlur(gray, (5, 5), 1.0)
    norm  = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return gray, blur, norm


# ============================================================
# 2. GRADIENT OPERATORS
# ============================================================

def compute_gradients(gray):
    """Compute gradient magnitude & direction using Sobel, Scharr, Prewitt, LoG."""
    g = gray.astype(np.float64)

    # Sobel
    sobel_x = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    sobel_mag = np.sqrt(sobel_x**2 + sobel_y**2)
    sobel_dir = np.arctan2(sobel_y, sobel_x) * 180 / np.pi

    # Scharr (more accurate than Sobel at 3×3)
    scharr_x = cv2.Scharr(g, cv2.CV_64F, 1, 0)
    scharr_y = cv2.Scharr(g, cv2.CV_64F, 0, 1)
    scharr_mag = np.sqrt(scharr_x**2 + scharr_y**2)

    # Prewitt (via skimage)
    prewitt_mag = filters.prewitt(g / 255.0) * 255.0

    # Laplacian of Gaussian (LoG)
    blur_log = cv2.GaussianBlur(g, (9, 9), 1.5)
    log = cv2.Laplacian(blur_log, cv2.CV_64F)

    return {
        'sobel_x': sobel_x, 'sobel_y': sobel_y,
        'sobel_mag': sobel_mag, 'sobel_dir': sobel_dir,
        'scharr_mag': scharr_mag,
        'prewitt_mag': prewitt_mag,
        'log': log
    }


# ============================================================
# 3. CANNY EDGE DETECTION
# ============================================================

def canny_edge_detection(gray):
    """Multi-threshold Canny edge detection."""
    results = {}
    for lo, hi, label in [(30, 80, 'low'), (50, 150, 'medium'), (80, 200, 'high')]:
        results[label] = cv2.Canny(gray, lo, hi)
    return results


# ============================================================
# 4. ROAD REGION OF INTEREST (ROI)
# ============================================================

def extract_roi(img):
    """Trapezoidal ROI mask for lower road region."""
    h, w = img.shape[:2]
    roi_pts = np.array([
        [int(w * 0.00), h],
        [int(w * 0.38), int(h * 0.40)],
        [int(w * 0.62), int(h * 0.40)],
        [w, h]
    ], dtype=np.int32)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [roi_pts], 255)
    if img.ndim == 2:
        return cv2.bitwise_and(img, img, mask=mask), mask
    return cv2.bitwise_and(img, img, mask=np.stack([mask]*3,-1)), mask


# ============================================================
# 5. LANE MARKING DETECTION
# ============================================================

def detect_lane_markings(gray_roi, roi_mask):
    """Detect lane markings via adaptive threshold + morphology."""
    # Adaptive threshold
    adapt = cv2.adaptiveThreshold(
        gray_roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, -8)
    adapt = cv2.bitwise_and(adapt, adapt, mask=roi_mask)

    # Morphological clean-up
    kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
    kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 6))
    horiz = cv2.morphologyEx(adapt, cv2.MORPH_OPEN, kernel_h)
    lanes = cv2.morphologyEx(horiz, cv2.MORPH_DILATE, kernel_v, iterations=2)

    # Hough line detection
    edges = cv2.Canny(gray_roi, 40, 120)
    edges = cv2.bitwise_and(edges, edges, mask=roi_mask)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180,
                             threshold=40, minLineLength=60, maxLineGap=25)
    return lanes, lines, adapt


# ============================================================
# 6. SURFACE INTENSITY ANALYSIS
# ============================================================

def analyze_surface_intensity(gray, roi_mask):
    """Analyze road surface intensity statistics row-by-row."""
    h = gray.shape[0]
    means, stds, skews = [], [], []
    start_row = int(h * 0.40)

    for r in range(start_row, h):
        row_vals = gray[r, roi_mask[r] > 0].astype(float)
        if len(row_vals) < 10:
            means.append(0); stds.append(0); skews.append(0)
            continue
        means.append(np.mean(row_vals))
        stds.append(np.std(row_vals))
        m3 = np.mean((row_vals - np.mean(row_vals))**3)
        s3 = (np.std(row_vals)**3) if np.std(row_vals) > 0 else 1
        skews.append(m3 / s3)

    return np.array(means), np.array(stds), np.array(skews), start_row


# ============================================================
# 7. GRADIENT STATISTICS
# ============================================================

def compute_gradient_stats(grads, roi_mask):
    """Compute gradient statistics within ROI."""
    mask_b = roi_mask > 0
    stats = {}
    for name in ['sobel_mag', 'scharr_mag', 'prewitt_mag']:
        vals = grads[name][mask_b]
        norm_vals = vals / (vals.max() + 1e-9) * 255
        stats[name] = {
            'mean': np.mean(norm_vals),
            'std': np.std(norm_vals),
            'max': np.max(norm_vals),
            'p90': np.percentile(norm_vals, 90),
            'p95': np.percentile(norm_vals, 95),
        }
    return stats


# ============================================================
# 8. FULL PIPELINE
# ============================================================

def run_pipeline(img_bgr, label="Image"):
    """Run complete road gradient detection pipeline."""
    print(f"\n[PIPELINE] Processing {label} ...")

    # Step 1 – Preprocessing
    gray, blur, norm = preprocess_image(img_bgr)
    print("  [1] Preprocessing done")

    # Step 2 – Gradients
    grads = compute_gradients(norm)
    print("  [2] Gradients computed")

    # Step 3 – Canny edges
    canny_results = canny_edge_detection(norm)
    print("  [3] Canny edges computed")

    # Step 4 – ROI
    gray_roi, roi_mask = extract_roi(norm)
    print("  [4] ROI extracted")

    # Step 5 – Lane markings
    lanes, lines, adapt = detect_lane_markings(gray_roi, roi_mask)
    print("  [5] Lane markings detected")

    # Step 6 – Surface intensity analysis
    means, stds, skews, start_row = analyze_surface_intensity(norm, roi_mask)
    print("  [6] Surface intensity analysed")

    # Step 7 – Gradient statistics
    grad_stats = compute_gradient_stats(grads, roi_mask)
    print("  [7] Gradient stats computed")

    return {
        'img_bgr': img_bgr,
        'gray': gray, 'blur': blur, 'norm': norm,
        'grads': grads,
        'canny': canny_results,
        'gray_roi': gray_roi, 'roi_mask': roi_mask,
        'lanes': lanes, 'hough_lines': lines, 'adapt': adapt,
        'intensity': {'means': means, 'stds': stds,
                      'skews': skews, 'start_row': start_row},
        'grad_stats': grad_stats,
        'label': label
    }


# ============================================================
# 9. VISUALISATION HELPERS
# ============================================================

def norm_disp(arr):
    """Normalize array to [0,255] uint8 for display."""
    a = arr.astype(np.float64)
    mn, mx = a.min(), a.max()
    if mx == mn:
        return np.zeros_like(arr, dtype=np.uint8)
    return ((a - mn) / (mx - mn) * 255).astype(np.uint8)


def overlay_lines(img_bgr, lines, color=(0, 255, 0), thick=2):
    """Draw Hough lines on a copy of img_bgr."""
    out = img_bgr.copy()
    if lines is not None:
        for l in lines:
            x1, y1, x2, y2 = l[0]
            cv2.line(out, (x1, y1), (x2, y2), color, thick)
    return out


# ============================================================
# 10. FIGURE GENERATORS
# ============================================================

def fig_preprocessing(res):
    fig, axes = plt.subplots(2, 3, figsize=(18, 9))
    fig.suptitle(f"TAHAP 1 – Preprocessing | {res['label']}",
                 fontsize=14, fontweight='bold', y=0.98)

    axes[0,0].imshow(cv2.cvtColor(res['img_bgr'], cv2.COLOR_BGR2RGB))
    axes[0,0].set_title("1a. Original (RGB)")

    axes[0,1].imshow(res['gray'], cmap='gray')
    axes[0,1].set_title("1b. Grayscale")

    axes[0,2].imshow(res['blur'], cmap='gray')
    axes[0,2].set_title("1c. Gaussian Blur (σ=1.0)")

    axes[1,0].imshow(res['norm'], cmap='gray')
    axes[1,0].set_title("1d. Normalized Intensity")

    # Histogram comparison
    axes[1,1].hist(res['gray'].ravel(), 256, [0,256], color='steelblue',
                   alpha=0.6, label='Grayscale', density=True)
    axes[1,1].hist(res['norm'].ravel(), 256, [0,256], color='orangered',
                   alpha=0.6, label='Normalized', density=True)
    axes[1,1].set_title("1e. Histogram Comparison")
    axes[1,1].set_xlabel("Intensity"); axes[1,1].set_ylabel("Density")
    axes[1,1].legend()

    # CLAHE-enhanced
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))
    clahe_img = clahe.apply(res['norm'])
    axes[1,2].imshow(clahe_img, cmap='gray')
    axes[1,2].set_title("1f. CLAHE Enhanced")

    for ax in axes.ravel():
        ax.axis('off') if ax.title.get_text() not in ["1e. Histogram Comparison"] else None
    axes[1,1].axis('on')

    plt.tight_layout()
    return fig


def fig_gradients(res):
    g = res['grads']
    fig, axes = plt.subplots(3, 3, figsize=(18, 13))
    fig.suptitle(f"TAHAP 2 – Gradien Intensitas | {res['label']}",
                 fontsize=14, fontweight='bold')

    im0 = axes[0,0].imshow(norm_disp(g['sobel_x']), cmap='RdBu_r')
    axes[0,0].set_title("2a. Sobel Gx"); plt.colorbar(im0, ax=axes[0,0])

    im1 = axes[0,1].imshow(norm_disp(g['sobel_y']), cmap='RdBu_r')
    axes[0,1].set_title("2b. Sobel Gy"); plt.colorbar(im1, ax=axes[0,1])

    im2 = axes[0,2].imshow(norm_disp(g['sobel_mag']), cmap='hot')
    axes[0,2].set_title("2c. Sobel Magnitude"); plt.colorbar(im2, ax=axes[0,2])

    im3 = axes[1,0].imshow(norm_disp(g['scharr_mag']), cmap='hot')
    axes[1,0].set_title("2d. Scharr Magnitude"); plt.colorbar(im3, ax=axes[1,0])

    im4 = axes[1,1].imshow(norm_disp(g['prewitt_mag']), cmap='hot')
    axes[1,1].set_title("2e. Prewitt Magnitude"); plt.colorbar(im4, ax=axes[1,1])

    im5 = axes[1,2].imshow(g['sobel_dir'], cmap='hsv', vmin=-180, vmax=180)
    axes[1,2].set_title("2f. Gradient Direction (°)"); plt.colorbar(im5, ax=axes[1,2])

    im6 = axes[2,0].imshow(norm_disp(g['log']), cmap='seismic')
    axes[2,0].set_title("2g. Laplacian of Gaussian"); plt.colorbar(im6, ax=axes[2,0])

    # Gradient magnitude distribution
    for name, color, label in [
        ('sobel_mag',   'steelblue', 'Sobel'),
        ('scharr_mag',  'orangered', 'Scharr'),
        ('prewitt_mag', 'seagreen',  'Prewitt')]:
        vals = norm_disp(g[name]).ravel()
        axes[2,1].hist(vals, 128, [0,256], color=color, alpha=0.55,
                       label=label, density=True)
    axes[2,1].set_title("2h. Gradient Magnitude Distribution")
    axes[2,1].set_xlabel("Magnitude"); axes[2,1].set_ylabel("Density")
    axes[2,1].legend(); axes[2,1].grid(alpha=0.3)

    # Operator comparison bar chart
    stats = res['grad_stats']
    ops   = ['sobel_mag', 'scharr_mag', 'prewitt_mag']
    x     = np.arange(len(ops))
    means = [stats[o]['mean'] for o in ops]
    stds  = [stats[o]['std']  for o in ops]
    bars  = axes[2,2].bar(x, means, 0.5, yerr=stds, capsize=6,
                          color=['steelblue','orangered','seagreen'], alpha=0.8)
    axes[2,2].set_xticks(x); axes[2,2].set_xticklabels(['Sobel','Scharr','Prewitt'])
    axes[2,2].set_title("2i. Operator Comparison (mean ± std)")
    axes[2,2].set_ylabel("Gradient Magnitude (norm.)"); axes[2,2].grid(axis='y', alpha=0.3)

    for ax in axes.ravel():
        if ax.title.get_text() not in ["2h. Gradient Magnitude Distribution",
                                        "2i. Operator Comparison (mean ± std)"]:
            ax.axis('off')
    for ax in [axes[2,1], axes[2,2]]:
        ax.axis('on')

    plt.tight_layout()
    return fig


def fig_canny_roi(res):
    fig, axes = plt.subplots(2, 3, figsize=(18, 9))
    fig.suptitle(f"TAHAP 3 – Canny Edges & ROI | {res['label']}",
                 fontsize=14, fontweight='bold')

    for i, (thr, key) in enumerate([('low','low'),('medium','medium'),('high','high')]):
        axes[0,i].imshow(res['canny'][key], cmap='gray')
        axes[0,i].set_title(f"3{chr(97+i)}. Canny ({thr})")

    axes[1,0].imshow(res['gray_roi'], cmap='gray')
    axes[1,0].set_title("3d. ROI Masked (grayscale)")

    roi_overlay = cv2.cvtColor(res['img_bgr'], cv2.COLOR_BGR2RGB).copy()
    contours, _ = cv2.findContours(res['roi_mask'], cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(roi_overlay, contours, -1, (255, 100, 0), 4)
    axes[1,1].imshow(roi_overlay)
    axes[1,1].set_title("3e. ROI Overlay on Original")

    # Edge pixel count by threshold
    labels = ['Low\n(30-80)', 'Medium\n(50-150)', 'High\n(80-200)']
    counts = [np.sum(res['canny'][k] > 0) for k in ['low','medium','high']]
    axes[1,2].bar(labels, counts, color=['#4CAF50','#FF9800','#F44336'], alpha=0.85)
    axes[1,2].set_title("3f. Edge Pixel Count vs Threshold")
    axes[1,2].set_ylabel("Number of Edge Pixels"); axes[1,2].grid(axis='y', alpha=0.3)
    for ax in axes.ravel():
        if ax.title.get_text() not in ["3f. Edge Pixel Count vs Threshold"]:
            ax.axis('off')
    axes[1,2].axis('on')

    plt.tight_layout()
    return fig


def fig_lanes(res):
    fig, axes = plt.subplots(2, 3, figsize=(18, 9))
    fig.suptitle(f"TAHAP 4 – Lane Marking Detection | {res['label']}",
                 fontsize=14, fontweight='bold')

    axes[0,0].imshow(res['adapt'], cmap='gray')
    axes[0,0].set_title("4a. Adaptive Threshold")

    axes[0,1].imshow(res['lanes'], cmap='gray')
    axes[0,1].set_title("4b. Lane Mask (Morphological)")

    line_img = overlay_lines(res['img_bgr'], res['hough_lines'],
                              color=(0,255,0), thick=2)
    axes[0,2].imshow(cv2.cvtColor(line_img, cv2.COLOR_BGR2RGB))
    axes[0,2].set_title(f"4c. Hough Lines ({len(res['hough_lines']) if res['hough_lines'] is not None else 0} detected)")

    # Final overlay
    lane_overlay = cv2.cvtColor(res['img_bgr'], cv2.COLOR_BGR2RGB).copy()
    lane_color   = np.zeros_like(lane_overlay)
    lane_color[res['lanes'] > 0] = [255, 230, 0]
    alpha = 0.55
    lane_overlay = cv2.addWeighted(lane_overlay, 1.0, lane_color, alpha, 0)
    axes[1,0].imshow(lane_overlay)
    axes[1,0].set_title("4d. Lane Overlay (Yellow)")

    # Gradient magnitude within lane regions
    sobel_in_lane = res['grads']['sobel_mag'][res['lanes'] > 0]
    sobel_outside = res['grads']['sobel_mag'][(res['roi_mask'] > 0) & (res['lanes'] == 0)]
    axes[1,1].hist(norm_disp(res['grads']['sobel_mag'])[res['lanes'] > 0].ravel(),
                   64, [0,256], color='gold', alpha=0.7, density=True, label='Lane')
    axes[1,1].hist(norm_disp(res['grads']['sobel_mag'])
                   [(res['roi_mask'] > 0) & (res['lanes'] == 0)].ravel(),
                   64, [0,256], color='slategray', alpha=0.6, density=True, label='Road (non-lane)')
    axes[1,1].set_title("4e. Gradient Dist: Lane vs Road")
    axes[1,1].set_xlabel("Sobel Magnitude"); axes[1,1].set_ylabel("Density")
    axes[1,1].legend(); axes[1,1].grid(alpha=0.3)

    # Hough line angle histogram
    if res['hough_lines'] is not None:
        angles = []
        for l in res['hough_lines']:
            x1,y1,x2,y2 = l[0]
            angles.append(np.degrees(np.arctan2(y2-y1, x2-x1)))
        axes[1,2].hist(angles, 36, [-180,180], color='steelblue', alpha=0.85)
        axes[1,2].set_title("4f. Hough Line Angle Distribution")
        axes[1,2].set_xlabel("Angle (°)"); axes[1,2].set_ylabel("Count")
        axes[1,2].axvline(0, color='red', ls='--', alpha=0.6)
        axes[1,2].grid(alpha=0.3)
    else:
        axes[1,2].text(0.5,0.5,'No lines detected', ha='center', va='center',
                       transform=axes[1,2].transAxes)
        axes[1,2].set_title("4f. Hough Line Angle Distribution")

    for ax in axes.ravel():
        if ax.title.get_text() not in [
                "4e. Gradient Dist: Lane vs Road",
                "4f. Hough Line Angle Distribution"]:
            ax.axis('off')
    for ax in [axes[1,1], axes[1,2]]:
        ax.axis('on')

    plt.tight_layout()
    return fig


def fig_surface_intensity(res):
    intensity = res['intensity']
    means, stds, skews = intensity['means'], intensity['stds'], intensity['skews']
    sr = intensity['start_row']
    rows = np.arange(sr, sr + len(means))

    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle(f"TAHAP 5 – Surface Intensity Analysis | {res['label']}",
                 fontsize=14, fontweight='bold')

    # Heat map of intensity along road
    heat = np.zeros_like(res['norm'], dtype=np.float32)
    for i, r in enumerate(rows):
        if r < heat.shape[0]:
            heat[r, res['roi_mask'][r] > 0] = means[i]
    im = axes[0,0].imshow(heat, cmap='inferno')
    axes[0,0].set_title("5a. Intensity Heatmap (Road ROI)")
    plt.colorbar(im, ax=axes[0,0])
    axes[0,0].axis('off')

    axes[0,1].plot(rows, means, color='royalblue', lw=1.5, label='Mean')
    axes[0,1].fill_between(rows, means-stds, means+stds,
                           alpha=0.25, color='royalblue', label='±1 std')
    axes[0,1].set_title("5b. Mean Intensity by Row")
    axes[0,1].set_xlabel("Image Row"); axes[0,1].set_ylabel("Intensity")
    axes[0,1].legend(); axes[0,1].grid(alpha=0.3)

    axes[0,2].plot(rows, stds, color='orangered', lw=1.5)
    axes[0,2].set_title("5c. Intensity Std Dev by Row")
    axes[0,2].set_xlabel("Image Row"); axes[0,2].set_ylabel("Std Dev")
    axes[0,2].grid(alpha=0.3)

    axes[1,0].plot(rows, skews, color='seagreen', lw=1.5)
    axes[1,0].axhline(0, color='gray', ls='--', alpha=0.6)
    axes[1,0].set_title("5d. Intensity Skewness by Row")
    axes[1,0].set_xlabel("Image Row"); axes[1,0].set_ylabel("Skewness")
    axes[1,0].grid(alpha=0.3)

    # 2D histogram of intensity vs gradient
    roi_px_intens = res['norm'][res['roi_mask'] > 0].ravel()
    roi_px_grad   = norm_disp(res['grads']['sobel_mag'])[res['roi_mask'] > 0].ravel()
    h2d, xe, ye = np.histogram2d(roi_px_intens, roi_px_grad, bins=64,
                                  range=[[0,255],[0,255]])
    axes[1,1].imshow(np.log1p(h2d.T), origin='lower', aspect='auto',
                     extent=[0,255,0,255], cmap='viridis')
    axes[1,1].set_title("5e. Intensity vs Gradient (2D hist, log)")
    axes[1,1].set_xlabel("Surface Intensity"); axes[1,1].set_ylabel("Sobel Magnitude")

    # Equalized histogram
    eq = exposure.equalize_hist(res['norm'])
    axes[1,2].hist(res['norm'].ravel(), 128, [0,256], density=True,
                   alpha=0.55, color='steelblue', label='Original')
    axes[1,2].hist((eq * 255).astype(np.uint8).ravel(), 128, [0,256], density=True,
                   alpha=0.55, color='orangered', label='Equalized')
    axes[1,2].set_title("5f. Intensity Histogram Equalization")
    axes[1,2].set_xlabel("Intensity"); axes[1,2].set_ylabel("Density")
    axes[1,2].legend(); axes[1,2].grid(alpha=0.3)

    for ax in [axes[0,1], axes[0,2], axes[1,0], axes[1,1], axes[1,2]]:
        ax.axis('on')

    plt.tight_layout()
    return fig


def fig_multi_image_comparison(results):
    """Compare gradient magnitude across all images."""
    n = len(results)
    fig, axes = plt.subplots(3, n, figsize=(7*n, 12))
    fig.suptitle("EVALUASI – Perbandingan Multi-Citra KITTI-Style",
                 fontsize=14, fontweight='bold')

    for i, res in enumerate(results):
        axes[0,i].imshow(cv2.cvtColor(res['img_bgr'], cv2.COLOR_BGR2RGB))
        axes[0,i].set_title(f"Original – {res['label']}")
        axes[0,i].axis('off')

        sobel_disp = norm_disp(res['grads']['sobel_mag'])
        im = axes[1,i].imshow(sobel_disp, cmap='hot')
        axes[1,i].set_title(f"Sobel Magnitude – {res['label']}")
        axes[1,i].axis('off')
        plt.colorbar(im, ax=axes[1,i], fraction=0.046, pad=0.04)

        line_img = overlay_lines(res['img_bgr'], res['hough_lines'],
                                  color=(0,255,0), thick=2)
        axes[2,i].imshow(cv2.cvtColor(line_img, cv2.COLOR_BGR2RGB))
        ln = len(res['hough_lines']) if res['hough_lines'] is not None else 0
        axes[2,i].set_title(f"Hough Lines ({ln}) – {res['label']}")
        axes[2,i].axis('off')

    plt.tight_layout()
    return fig


def fig_evaluation_metrics(results):
    """Summary metrics across images."""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle("EVALUASI – Metrik & Perbandingan Operator",
                 fontsize=14, fontweight='bold')

    labels    = [r['label'] for r in results]
    x         = np.arange(len(labels))
    ops       = ['sobel_mag','scharr_mag','prewitt_mag']
    op_labels = ['Sobel','Scharr','Prewitt']
    colors    = ['steelblue','orangered','seagreen']
    w         = 0.25

    # Mean gradient
    for j, (op, olabel, c) in enumerate(zip(ops, op_labels, colors)):
        means = [r['grad_stats'][op]['mean'] for r in results]
        axes[0,0].bar(x + j*w - w, means, w, label=olabel, color=c, alpha=0.8)
    axes[0,0].set_xticks(x); axes[0,0].set_xticklabels(labels)
    axes[0,0].set_title("Mean Gradient Magnitude per Image")
    axes[0,0].set_ylabel("Mean Magnitude"); axes[0,0].legend(); axes[0,0].grid(axis='y',alpha=0.3)

    # P95 gradient
    for j, (op, olabel, c) in enumerate(zip(ops, op_labels, colors)):
        p95s = [r['grad_stats'][op]['p95'] for r in results]
        axes[0,1].bar(x + j*w - w, p95s, w, label=olabel, color=c, alpha=0.8)
    axes[0,1].set_xticks(x); axes[0,1].set_xticklabels(labels)
    axes[0,1].set_title("P95 Gradient Magnitude per Image")
    axes[0,1].set_ylabel("P95 Magnitude"); axes[0,1].legend(); axes[0,1].grid(axis='y',alpha=0.3)

    # Hough line count
    line_counts = [len(r['hough_lines']) if r['hough_lines'] is not None else 0
                   for r in results]
    axes[0,2].bar(labels, line_counts, color='mediumpurple', alpha=0.85)
    axes[0,2].set_title("Jumlah Hough Lines per Image")
    axes[0,2].set_ylabel("Jumlah Line"); axes[0,2].grid(axis='y',alpha=0.3)
    for i, v in enumerate(line_counts):
        axes[0,2].text(i, v + 0.5, str(v), ha='center', fontweight='bold')

    # SNR proxy (mean / std of gradient)
    for j, (op, olabel, c) in enumerate(zip(ops, op_labels, colors)):
        snr = [r['grad_stats'][op]['mean'] / (r['grad_stats'][op]['std'] + 1e-6)
               for r in results]
        axes[1,0].bar(x + j*w - w, snr, w, label=olabel, color=c, alpha=0.8)
    axes[1,0].set_xticks(x); axes[1,0].set_xticklabels(labels)
    axes[1,0].set_title("Signal-to-Noise Ratio (mean/std)")
    axes[1,0].set_ylabel("SNR"); axes[1,0].legend(); axes[1,0].grid(axis='y',alpha=0.3)

    # Road intensity mean
    for i, res in enumerate(results):
        means = res['intensity']['means']
        axes[1,1].plot(means, label=res['label'], lw=1.5)
    axes[1,1].set_title("Road Intensity Profile per Image")
    axes[1,1].set_xlabel("Row offset from horizon"); axes[1,1].set_ylabel("Mean Intensity")
    axes[1,1].legend(); axes[1,1].grid(alpha=0.3)

    # Sobel magnitude profile along road depth
    for i, res in enumerate(results):
        sr = res['intensity']['start_row']
        h  = res['norm'].shape[0]
        profile = []
        for r in range(sr, h):
            mask_row = res['roi_mask'][r] > 0
            vals = norm_disp(res['grads']['sobel_mag'])[r, mask_row]
            profile.append(np.mean(vals) if len(vals) > 0 else 0)
        axes[1,2].plot(profile, label=res['label'], lw=1.5)
    axes[1,2].set_title("Sobel Gradient Profile (Road Depth)")
    axes[1,2].set_xlabel("Row offset from horizon"); axes[1,2].set_ylabel("Mean Sobel")
    axes[1,2].legend(); axes[1,2].grid(alpha=0.3)

    plt.tight_layout()
    return fig


# ============================================================
# 11. MAIN
# ============================================================

def main():
    print("=" * 60)
    print("  GRADIEN INTENSITAS – DETEKSI STRUKTUR JALAN")
    print("  Dataset: KITTI Vision Dataset (Synthetic)")
    print("=" * 60)

    # --- Load/generate images ---
    images = load_or_generate_images(n=3)
    img_labels = ['KITTI_0001', 'KITTI_0002', 'KITTI_0003']

    # --- Run pipeline for each image ---
    results = []
    for img, label in zip(images, img_labels):
        res = run_pipeline(img, label=label)
        results.append(res)

    # --- Generate all figures ---
    print("\n[FIGURES] Generating visualizations ...")
    figs = {}

    for i, res in enumerate(results):
        figs[f'preproc_{i}']   = fig_preprocessing(res)
        figs[f'gradient_{i}']  = fig_gradients(res)
        figs[f'canny_roi_{i}'] = fig_canny_roi(res)
        figs[f'lanes_{i}']     = fig_lanes(res)
        figs[f'surface_{i}']   = fig_surface_intensity(res)

    figs['multi_compare'] = fig_multi_image_comparison(results)
    figs['evaluation']    = fig_evaluation_metrics(results)

    # --- Save all figures ---
    import os
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FIG_DIR = os.path.join(BASE_DIR, 'figures')
    os.makedirs(FIG_DIR, exist_ok=True)

    fig_paths = {}
    for key, fig in figs.items():
        path = os.path.join(FIG_DIR, f'{key}.png')
        fig.savefig(path, dpi=120, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        fig_paths[key] = path
        print(f"  Saved: {path}")

    print(f"\n[DONE] {len(fig_paths)} figures saved.")
    return results, fig_paths


if __name__ == '__main__':
    results, fig_paths = main()
    print("\nScript selesai dieksekusi.")
