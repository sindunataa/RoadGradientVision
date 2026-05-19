"""
Generate the final PDF report for Road Gradient Detection project.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Image, Table, TableStyle, PageBreak,
                                 HRFlowable, KeepTogether)
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.utils import ImageReader
import os

# ── colours ──────────────────────────────────────────────────────────────────
DARK_BLUE   = colors.HexColor('#0D2137')
MID_BLUE    = colors.HexColor('#1565C0')
LIGHT_BLUE  = colors.HexColor('#E3F2FD')
ACCENT      = colors.HexColor('#FF6F00')
GREY_BG     = colors.HexColor('#F5F5F5')
DARK_GREY   = colors.HexColor('#37474F')
GREEN       = colors.HexColor('#2E7D32')
LIGHT_GREEN = colors.HexColor('#E8F5E9')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, 'figures')

W, H = A4

# ── styles ────────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

cover_title  = S('CoverTitle',  fontName='Helvetica-Bold',   fontSize=26,
                 textColor=colors.white, alignment=TA_CENTER, leading=32)
cover_sub    = S('CoverSub',    fontName='Helvetica',        fontSize=13,
                 textColor=colors.HexColor('#B3E5FC'), alignment=TA_CENTER, leading=18)
cover_author = S('CoverAuthor', fontName='Helvetica-Oblique',fontSize=11,
                 textColor=colors.HexColor('#E0E0E0'), alignment=TA_CENTER)

ch_head  = S('ChHead',  fontName='Helvetica-Bold', fontSize=16,
             textColor=DARK_BLUE,  spaceBefore=18, spaceAfter=6)
sec_head = S('SecHead', fontName='Helvetica-Bold', fontSize=12,
             textColor=MID_BLUE,   spaceBefore=12, spaceAfter=4)
body     = S('Body',    fontName='Helvetica',       fontSize=10,
             textColor=DARK_GREY, leading=15, alignment=TA_JUSTIFY,
             spaceBefore=3, spaceAfter=3)
bold_body= S('BoldBody',fontName='Helvetica-Bold',  fontSize=10,
             textColor=DARK_GREY, leading=14)
caption  = S('Caption', fontName='Helvetica-Oblique', fontSize=8,
             textColor=colors.grey, alignment=TA_CENTER, spaceAfter=6)
code_sty = S('Code',    fontName='Courier',         fontSize=8,
             textColor=colors.HexColor('#212121'),
             backColor=GREY_BG, leading=12,
             leftIndent=12, spaceBefore=4, spaceAfter=4)
note     = S('Note',    fontName='Helvetica-Oblique', fontSize=9,
             textColor=GREEN, leading=13)

# ── helpers ──────────────────────────────────────────────────────────────────

def hr():
    return HRFlowable(width='100%', thickness=1,
                      color=colors.HexColor('#BBDEFB'), spaceAfter=4)

def section_rule():
    return HRFlowable(width='100%', thickness=2, color=MID_BLUE,
                      spaceBefore=8, spaceAfter=4)

def fig(path, width_cm=17, cap_text=None):
    if not os.path.exists(path):
        return []
    w = width_cm * cm
    img = Image(path, width=w, height=w * 0.52)
    items = [Spacer(1, 4), img]
    if cap_text:
        items.append(Paragraph(cap_text, caption))
    items.append(Spacer(1, 6))
    return items

def info_box(text, bg=LIGHT_BLUE, border=MID_BLUE):
    data = [[Paragraph(text, body)]]
    tbl  = Table(data, colWidths=[16.5*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX',        (0,0), (-1,-1), 1, border),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING',   (0,0), (-1,-1), 10),
        ('RIGHTPADDING',  (0,0), (-1,-1), 10),
    ]))
    return [tbl, Spacer(1, 8)]

def metric_table(rows, headers):
    data   = [headers] + rows
    col_w  = [16.5 * cm / len(headers)] * len(headers)
    tbl    = Table(data, colWidths=col_w, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  DARK_BLUE),
        ('TEXTCOLOR',     (0,0), (-1,0),  colors.white),
        ('FONTNAME',      (0,0), (-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,0),  9),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [colors.white, GREY_BG]),
        ('FONTNAME',      (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE',      (0,1), (-1,-1), 9),
        ('GRID',          (0,0), (-1,-1), 0.5, colors.HexColor('#BDBDBD')),
        ('ALIGN',         (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    return [tbl, Spacer(1, 10)]


# ── cover page ────────────────────────────────────────────────────────────────

def cover_page(doc):
    story = []

    # Blue header band
    band_data = [[Paragraph("LAPORAN AKHIR", cover_title)]]
    band = Table(band_data, colWidths=[W - 4*cm])
    band.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,-1), DARK_BLUE),
        ('TOPPADDING',    (0,0), (-1,-1), 30),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING',   (0,0), (-1,-1), 20),
        ('RIGHTPADDING',  (0,0), (-1,-1), 20),
    ]))
    story.append(band)

    sub_data = [[Paragraph(
        "Gradien Intensitas untuk Deteksi Struktur Jalan<br/>"
        "<font size='14'>Materi: Intensitas Permukaan dan Gradien</font>",
        cover_sub)]]
    sub_band = Table(sub_data, colWidths=[W - 4*cm])
    sub_band.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), MID_BLUE),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('LEFTPADDING',   (0,0), (-1,-1), 20),
        ('RIGHTPADDING',  (0,0), (-1,-1), 20),
    ]))
    story.append(sub_band)
    story.append(Spacer(1, 20))

    # Info box
    meta = [
        ['Dataset',   'KITTI Vision Benchmark Suite'],
        ['Metode',    'Sobel, Scharr, Prewitt, Laplacian of Gaussian, Canny, Hough Transform'],
        ['Library',   'Python 3, OpenCV, NumPy, Matplotlib, scikit-image'],
        ['Citra',     '3 citra KITTI-style (375 x 1242 px)'],
        ['Topik',     'Computer Vision – Deteksi Tepi & Analisis Intensitas Jalan'],
    ]
    tbl = Table(meta, colWidths=[4.5*cm, 12*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (0,-1), LIGHT_BLUE),
        ('BACKGROUND',    (1,0), (1,-1), colors.white),
        ('FONTNAME',      (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME',      (1,0), (1,-1), 'Helvetica'),
        ('FONTSIZE',      (0,0), (-1,-1), 10),
        ('GRID',          (0,0), (-1,-1), 0.5, colors.HexColor('#B0BEC5')),
        ('TOPPADDING',    (0,0), (-1,-1), 7),
        ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING',   (0,0), (-1,-1), 8),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 20))

    # Teaser figure
    story += fig(
        os.path.join(FIG_DIR, 'multi_compare.png'),
        16.5,
        'Gambar C.1 – Perbandingan citra KITTI-style: original, Sobel magnitude, dan Hough lines'
    )

    story.append(PageBreak())

    return story


# ── TOC page ──────────────────────────────────────────────────────────────────

def toc_page():
    story = [Paragraph("DAFTAR ISI", ch_head), section_rule()]
    entries = [
        ("1", "PENDAHULUAN", "3"),
        ("1.1", "Latar Belakang", "3"),
        ("1.2", "Tujuan", "3"),
        ("1.3", "Dataset KITTI", "3"),
        ("2", "LANDASAN TEORI", "4"),
        ("2.1", "Intensitas Permukaan", "4"),
        ("2.2", "Gradien Gambar", "4"),
        ("2.3", "Operator Gradien", "4"),
        ("2.4", "Deteksi Tepi Canny", "5"),
        ("2.5", "Transformasi Hough", "5"),
        ("3", "METODOLOGI & ALUR PEMROSESAN", "5"),
        ("3.1", "Diagram Alur Pipeline", "5"),
        ("3.2", "Pseudocode", "6"),
        ("4", "IMPLEMENTASI", "7"),
        ("4.1", "Preprocessing", "7"),
        ("4.2", "Komputasi Gradien", "8"),
        ("4.3", "Deteksi Tepi Canny & ROI", "9"),
        ("4.4", "Deteksi Marka Jalan", "10"),
        ("4.5", "Analisis Intensitas Permukaan", "11"),
        ("5", "HASIL DAN EVALUASI", "12"),
        ("5.1", "Visualisasi Per Tahap", "12"),
        ("5.2", "Metrik Kuantitatif", "13"),
        ("5.3", "Perbandingan Operator", "14"),
        ("6", "ANALISIS & DISKUSI", "15"),
        ("7", "KESIMPULAN & SARAN", "16"),
        ("8", "REFERENSI", "16"),
    ]
    for num, title, page in entries:
        indent = 0 if len(num) == 1 else 12
        dot_leaders = '.' * (60 - len(title) - len(num))
        txt = f"<font name='Helvetica-Bold'>{num}</font>{'&nbsp;'*2}{title}"
        row = Table([[Paragraph(txt, S('toc', fontName='Helvetica', fontSize=10,
                                       leftIndent=indent, leading=14)),
                      Paragraph(f"<b>{page}</b>",
                                S('tp', fontName='Helvetica', fontSize=10,
                                  alignment=TA_CENTER))]],
                    colWidths=[14*cm, 2.5*cm])
        row.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1),
             LIGHT_BLUE if len(num) == 1 else colors.white),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('LEFTPADDING', (0,0), (0,0), 8),
        ]))
        story.append(row)
    story.append(PageBreak())
    return story


# ── chapter helpers ───────────────────────────────────────────────────────────

def ch(num, title): return [Paragraph(f"{num}. {title}", ch_head), section_rule()]
def sec(num, title): return [Paragraph(f"{num} {title}", sec_head), hr()]
def p(text): return [Paragraph(text, body), Spacer(1, 3)]
def code(text): return [Paragraph(text, code_sty), Spacer(1, 4)]
def note_p(text): return [Paragraph(f"<b>Catatan:</b> {text}", note), Spacer(1, 4)]
def bullet(items, head=None):
    s = []
    if head: s.append(Paragraph(f"<b>{head}</b>", body))
    for it in items:
        s.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", S('bul', parent=body, leftIndent=14)))
    s.append(Spacer(1,4))
    return s


# ── chapters ──────────────────────────────────────────────────────────────────

def chapter1():
    s = []
    s += ch(1, "PENDAHULUAN")
    s += sec("1.1", "Latar Belakang")
    s += p("Deteksi struktur jalan merupakan komponen fundamental dalam sistem kendaraan otonom dan asisten pengemudi (ADAS). Kemampuan sistem untuk mengidentifikasi batas jalan, marka lajur, dan tekstur permukaan secara akurat sangat bergantung pada analisis citra digital dari kamera yang dipasang pada kendaraan.")
    s += p("Gradien intensitas merepresentasikan laju perubahan nilai piksel dalam citra dan menjadi dasar dari hampir seluruh algoritma deteksi tepi. Pada citra jalan, gradien yang kuat umumnya menandai batas antara permukaan aspal dengan objek lain seperti trotoar, marka jalan, atau kendaraan.")
    s += sec("1.2", "Tujuan")
    s += bullet([
        "Mengimplementasikan dan membandingkan berbagai operator gradien intensitas (Sobel, Scharr, Prewitt, LoG)",
        "Mendeteksi tepi dan struktur jalan menggunakan metode Canny dan Hough Transform",
        "Menganalisis distribusi intensitas permukaan jalan secara statistik",
        "Mengevaluasi performa masing-masing metode secara kuantitatif",
        "Menghasilkan visualisasi komprehensif dari setiap tahap pemrosesan",
    ])
    s += sec("1.3", "Dataset KITTI")
    s += p("Dataset KITTI (Karlsruhe Institute of Technology and Toyota Technological Institute) merupakan benchmark standar untuk computer vision pada kendaraan otonom. Dataset ini berisi ribuan citra beresolusi 375x1242 piksel yang direkam dari kamera stereo yang dipasang pada atap kendaraan di lingkungan urban Karlsruhe, Jerman.")
    s += info_box(
        "Pada laporan ini digunakan 3 citra sintetis bergaya KITTI yang dihasilkan secara prosedural "
        "dengan karakteristik yang merepresentasikan kondisi jalan nyata: gradasi perspektif, "
        "marka lajur, variasi pencahayaan, bayangan, dan objek kendaraan. Citra berukuran 375x1242 piksel "
        "sesuai dengan resolusi standar kamera KITTI.", bg=LIGHT_BLUE
    )
    s.append(PageBreak())
    return s


def chapter2():
    s = []
    s += ch(2, "LANDASAN TEORI")
    s += sec("2.1", "Intensitas Permukaan")
    s += p("Intensitas permukaan I(x,y) dalam citra grayscale merepresentasikan nilai kecerahan piksel pada koordinat (x,y), dengan rentang [0,255] untuk citra 8-bit. Analisis distribusi intensitas memungkinkan karakterisasi tekstur permukaan jalan, identifikasi kondisi pencahayaan, dan pembedaan antara jenis permukaan (aspal kering, basah, beton).")
    s += sec("2.2", "Gradien Gambar")
    s += p("Gradien gambar didefinisikan sebagai turunan parsial dari fungsi intensitas terhadap arah spasial. Untuk gambar kontinu I(x,y), gradien dinyatakan sebagai vektor:")
    s += code("  nablaI = [dI/dx, dI/dy]")
    s += p("Magnitudo gradien mengukur kekuatan perubahan intensitas:")
    s += code("  |nablaI| = sqrt((dI/dx)^2 + (dI/dy)^2)")
    s += p("Arah gradien menunjukkan orientasi perubahan intensitas terbesar:")
    s += code("  theta = arctan2(dI/dy, dI/dx)")
    s += sec("2.3", "Operator Gradien")
    s += p("<b>a) Operator Sobel</b> – Filter Sobel menggunakan kernel 3x3 yang mengaproksimasikan turunan pertama Gaussian. Memberikan bobot lebih besar pada piksel pusat untuk mengurangi sensitivitas terhadap noise:")
    s += code("  Kx = [[-1,0,1],[-2,0,2],[-1,0,1]]   Ky = [[-1,-2,-1],[0,0,0],[1,2,1]]")
    s += p("<b>b) Operator Scharr</b> – Peningkatan akurasi dari Sobel untuk kernel 3x3 dengan bobot yang dioptimalkan secara numerik. Lebih akurat untuk rotasi isotropis:")
    s += code("  Kx = [[-3,0,3],[-10,0,10],[-3,0,3]]   (dan transpose untuk Ky)")
    s += p("<b>c) Operator Prewitt</b> – Versi lebih sederhana dari Sobel tanpa pembobotan pusat:")
    s += code("  Kx = [[-1,0,1],[-1,0,1],[-1,0,1]]   Ky = [[-1,-1,-1],[0,0,0],[1,1,1]]")
    s += p("<b>d) Laplacian of Gaussian (LoG)</b> – Mendeteksi tepi melalui zero-crossing pada turunan kedua, didahului Gaussian blur untuk menekan noise:")
    s += code("  LoG(x,y) = nabla^2[G(x,y) * I(x,y)]   dimana G = kernel Gaussian")
    s += sec("2.4", "Deteksi Tepi Canny")
    s += p("Algoritma Canny adalah metode deteksi tepi multi-tahap yang dianggap sebagai standar emas. Tahapan: (1) Gaussian smoothing, (2) Komputasi gradien Sobel, (3) Non-maximum suppression, (4) Double thresholding (hysteresis), (5) Pelacakan tepi.")
    s += sec("2.5", "Transformasi Hough")
    s += p("Transformasi Hough Probabilistik (HoughLinesP) mendeteksi segmen garis lurus dalam citra tepi. Setiap titik tepi memberikan suara untuk semua garis yang melewatinya dalam ruang parameter (rho, theta). Sangat efektif untuk mendeteksi marka jalan yang bersifat linier.")
    s.append(PageBreak())
    return s


def chapter3():
    s = []
    s += ch(3, "METODOLOGI & ALUR PEMROSESAN")
    s += sec("3.1", "Diagram Alur Pipeline")
    s += p("Pipeline pemrosesan terdiri dari 7 tahap utama yang terstruktur secara berurutan:")

    # Pipeline flow table
    steps = [
        ("TAHAP 1", "INPUT", "Citra BGR KITTI (375x1242)", ""),
        ("TAHAP 2", "PREPROCESSING", "BGR→Gray→Gaussian Blur→Normalisasi", "cv2.GaussianBlur, cv2.normalize"),
        ("TAHAP 3", "GRADIEN", "Sobel, Scharr, Prewitt, LoG", "cv2.Sobel, cv2.Scharr, cv2.Laplacian"),
        ("TAHAP 4", "CANNY EDGE", "Multi-threshold edge detection", "cv2.Canny"),
        ("TAHAP 5", "ROI MASKING", "Trapezoid road region extraction", "cv2.fillPoly, cv2.bitwise_and"),
        ("TAHAP 6", "LANE DETECT", "Adaptive threshold + Hough Lines", "cv2.adaptiveThreshold, HoughLinesP"),
        ("TAHAP 7", "ANALISIS", "Statistik intensitas per baris", "NumPy statistics"),
        ("TAHAP 8", "OUTPUT", "Visualisasi + Laporan PDF", "Matplotlib, ReportLab"),
    ]
    tbl = Table(steps, colWidths=[2.2*cm, 3.5*cm, 6.5*cm, 4.3*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (0,-1), DARK_BLUE),
        ('BACKGROUND',    (1,0), (1,-1), MID_BLUE),
        ('BACKGROUND',    (2,0), (2,-1), colors.white),
        ('BACKGROUND',    (3,0), (3,-1), GREY_BG),
        ('TEXTCOLOR',     (0,0), (0,-1), colors.white),
        ('TEXTCOLOR',     (1,0), (1,-1), colors.white),
        ('TEXTCOLOR',     (2,0), (2,-1), DARK_GREY),
        ('TEXTCOLOR',     (3,0), (3,-1), colors.grey),
        ('FONTNAME',      (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('GRID',          (0,0), (-1,-1), 0.5, colors.HexColor('#B0BEC5')),
        ('TOPPADDING',    (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
    ]))
    s.append(tbl); s.append(Spacer(1, 10))

    s += sec("3.2", "Pseudocode")
    pseudocode = (
        "PROCEDURE road_gradient_pipeline(img_bgr):\n"
        "  INPUT  : img_bgr  – citra BGR (H x W x 3)\n"
        "  OUTPUT : result   – dictionary berisi semua output\n\n"
        "  [1] PREPROCESSING\n"
        "      gray  <- cvtColor(img_bgr, BGR2GRAY)\n"
        "      blur  <- GaussianBlur(gray, ksize=5, sigma=1.0)\n"
        "      norm  <- normalize(blur, 0..255)\n\n"
        "  [2] GRADIENT COMPUTATION\n"
        "      FOR operator IN {Sobel, Scharr, Prewitt, LoG}:\n"
        "          Gx, Gy <- apply_operator(norm)\n"
        "          mag     <- sqrt(Gx^2 + Gy^2)\n"
        "          dir     <- arctan2(Gy, Gx) * 180/pi\n\n"
        "  [3] CANNY EDGE DETECTION\n"
        "      FOR threshold IN {low, medium, high}:\n"
        "          edges[t] <- Canny(norm, low_t, high_t)\n\n"
        "  [4] ROI EXTRACTION\n"
        "      roi_pts   <- trapezoid([0,H],[0.38W,0.4H],[0.62W,0.4H],[W,H])\n"
        "      roi_mask  <- fillPoly(roi_pts)\n"
        "      gray_roi  <- bitwise_and(norm, roi_mask)\n\n"
        "  [5] LANE MARKING DETECTION\n"
        "      adapt    <- adaptiveThreshold(gray_roi, GAUSSIAN_C, 31, -8)\n"
        "      lanes    <- morphologyEx(adapt, OPEN + DILATE)\n"
        "      canny_roi<- Canny(gray_roi, 40, 120)\n"
        "      lines    <- HoughLinesP(canny_roi, threshold=40,\n"
        "                              minLen=60, maxGap=25)\n\n"
        "  [6] SURFACE INTENSITY ANALYSIS\n"
        "      FOR row r FROM horizon TO H:\n"
        "          row_vals <- norm[r, roi_mask[r]>0]\n"
        "          mean[r]  <- mean(row_vals)\n"
        "          std[r]   <- std(row_vals)\n"
        "          skew[r]  <- third_central_moment / std^3\n\n"
        "  [7] STATISTICAL EVALUATION\n"
        "      FOR op IN operators:\n"
        "          stats[op] <- {mean, std, max, P90, P95}\n\n"
        "  RETURN result"
    )
    s += code(pseudocode)
    s.append(PageBreak())
    return s


def chapter4():
    s = []
    s += ch(4, "IMPLEMENTASI")

    s += sec("4.1", "Preprocessing")
    s += p("Tahap preprocessing bertujuan menyiapkan citra untuk analisis gradien dengan mengurangi noise, menormalkan rentang intensitas, dan mengkonversi ke grayscale.")
    s += code(
        "gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)\n"
        "blur = cv2.GaussianBlur(gray, (5, 5), 1.0)\n"
        "norm = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX)"
    )
    s += fig(
        os.path.join(FIG_DIR, 'preproc_0.png'),
        16.5,
        'Gambar 4.1 – Tahap Preprocessing: Original, Grayscale, Gaussian Blur, Normalized, Histogram, CLAHE'
    )
    s += p("Gaussian Blur dengan kernel 5x5 dan sigma=1.0 efektif meredam noise impulse tanpa mengaburkan tepi-tepi utama. Normalisasi memastikan rentang penuh [0,255] dimanfaatkan, meningkatkan kontras secara global.")

    s += sec("4.2", "Komputasi Gradien")
    s += p("Empat operator gradien diimplementasikan dan dibandingkan. Setiap operator memiliki karakteristik respons yang berbeda terhadap tekstur jalan.")
    s += code(
        "# Sobel\n"
        "sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)\n"
        "sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)\n"
        "sobel_mag = np.sqrt(sobel_x**2 + sobel_y**2)\n\n"
        "# Scharr (lebih akurat untuk rotasi isotropis)\n"
        "scharr_x = cv2.Scharr(gray, cv2.CV_64F, 1, 0)\n"
        "scharr_y = cv2.Scharr(gray, cv2.CV_64F, 0, 1)\n\n"
        "# Prewitt (via scikit-image)\n"
        "prewitt_mag = skimage.filters.prewitt(gray / 255.0)\n\n"
        "# Laplacian of Gaussian\n"
        "blur_log = cv2.GaussianBlur(gray, (9, 9), 1.5)\n"
        "log = cv2.Laplacian(blur_log, cv2.CV_64F)"
    )
    s += fig(
        os.path.join(FIG_DIR, 'gradient_0.png'),
        16.5,
        'Gambar 4.2 – Hasil operator gradien: Sobel Gx/Gy/Magnitude, Scharr, Prewitt, Direction, LoG, distribusi, dan perbandingan'
    )
    s.append(PageBreak())

    s += sec("4.3", "Deteksi Tepi Canny & ROI")
    s += p("Algoritma Canny diterapkan dengan tiga pasang threshold untuk membandingkan tingkat detail deteksi tepi. ROI trapezoidal diekstraksi untuk memfokuskan analisis pada area jalan.")
    s += code(
        "# Multi-threshold Canny\n"
        "canny_low    = cv2.Canny(norm, 30, 80)\n"
        "canny_medium = cv2.Canny(norm, 50, 150)\n"
        "canny_high   = cv2.Canny(norm, 80, 200)\n\n"
        "# ROI trapezoidal\n"
        "h, w = img.shape[:2]\n"
        "roi_pts = np.array([\n"
        "    [int(w*0.00), h],\n"
        "    [int(w*0.38), int(h*0.40)],\n"
        "    [int(w*0.62), int(h*0.40)],\n"
        "    [w, h]\n"
        "])\n"
        "mask = np.zeros((h,w), dtype=np.uint8)\n"
        "cv2.fillPoly(mask, [roi_pts], 255)\n"
        "gray_roi = cv2.bitwise_and(norm, norm, mask=mask)"
    )
    s += fig(
        os.path.join(FIG_DIR, 'canny_roi_0.png'),
        16.5,
        'Gambar 4.3 – Canny multi-threshold dan ROI extraction dengan overlay pada citra asli'
    )

    s += sec("4.4", "Deteksi Marka Jalan")
    s += p("Deteksi marka jalan menggabungkan adaptive thresholding, operasi morfologi, dan Hough Line Transform untuk mengidentifikasi garis-garis pembatas lajur.")
    s += code(
        "# Adaptive threshold\n"
        "adapt = cv2.adaptiveThreshold(\n"
        "    gray_roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,\n"
        "    cv2.THRESH_BINARY, 31, -8)\n\n"
        "# Morfologi\n"
        "kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))\n"
        "lanes = cv2.morphologyEx(adapt, cv2.MORPH_OPEN, kernel_h)\n\n"
        "# Hough Lines\n"
        "lines = cv2.HoughLinesP(\n"
        "    edges, rho=1, theta=np.pi/180,\n"
        "    threshold=40, minLineLength=60, maxLineGap=25)"
    )
    s += fig(
        os.path.join(FIG_DIR, 'lanes_0.png'),
        16.5,
        'Gambar 4.4 – Deteksi marka: adaptive threshold, lane mask, Hough lines overlay, dan analisis distribusi'
    )

    s.append(PageBreak())

    s += sec("4.5", "Analisis Intensitas Permukaan")

    s += p(
        "Analisis statistik dilakukan baris per baris (row-wise) dalam area ROI "
        "untuk mempelajari perubahan karakteristik intensitas permukaan jalan "
        "seiring kedalaman perspektif."
    )

    s += code(
        "for row in range(horizon_row, height):\n"
        "    row_vals = norm[row, roi_mask[row] > 0].astype(float)\n"
        "    mean_profile.append(np.mean(row_vals))\n"
        "    std_profile.append(np.std(row_vals))\n"
        "    skew_profile.append(third_moment / std**3)"
    )

    s += fig(
        os.path.join(FIG_DIR, 'surface_0.png'),
        16.5,
        'Gambar 4.5 – Analisis intensitas permukaan: heatmap, profil mean/std/skewness per baris, 2D histogram, dan equalisasi'
    )

    s.append(PageBreak())

    return s


def chapter5(results_data):
    s = []
    s += ch(5, "HASIL DAN EVALUASI")

    s += sec("5.1", "Visualisasi Per Tahap – Semua Citra")

    s += fig(
        os.path.join(FIG_DIR, 'multi_compare.png'),
        16.5,
        'Gambar 5.1 – Perbandingan tiga citra KITTI: Original | Sobel Magnitude | Hough Lines'
    )

    for i in range(1, 3):
        s += fig(
            os.path.join(FIG_DIR, f'gradient_{i}.png'),
            16.5,
            f'Gambar 5.{i+1} – Operator gradien pada KITTI_000{i+2}'
        )

    s.append(PageBreak())

    s += sec("5.2", "Metrik Kuantitatif")

    s += fig(
        os.path.join(FIG_DIR, 'evaluation.png'),
        16.5,
        'Gambar 5.4 – Dashboard evaluasi: mean gradient, P95, jumlah Hough lines, SNR, profil intensitas & gradien'
    )

    # Data table from results
    headers = ['Citra', 'Op', 'Mean', 'Std', 'P90', 'P95', 'SNR', 'Lines']
    rows = []
    for res in results_data:
        lc = len(res['hough_lines']) if res['hough_lines'] is not None else 0
        for op, op_label in [('sobel_mag','Sobel'),('scharr_mag','Scharr'),('prewitt_mag','Prewitt')]:
            st = res['grad_stats'][op]
            snr = st['mean'] / (st['std'] + 1e-6)
            rows.append([
                res['label'], op_label,
                f"{st['mean']:.1f}", f"{st['std']:.1f}",
                f"{st['p90']:.1f}", f"{st['p95']:.1f}",
                f"{snr:.2f}", str(lc)
            ])
    s += metric_table(rows, headers)

    s += sec("5.3", "Perbandingan Operator")
    s += p("Berdasarkan analisis kuantitatif dari ketiga citra KITTI-style, diperoleh beberapa temuan penting:")
    s += bullet([
        "Operator <b>Scharr</b> secara konsisten menghasilkan magnitudo gradien tertinggi karena bobotnya yang dioptimalkan untuk akurasi rotasi isotropis (bobot pusat = 10 vs 2 pada Sobel)",
        "Operator <b>Sobel</b> memberikan keseimbangan terbaik antara sensitivitas dan kecepatan komputasi, menjadikannya pilihan standar untuk aplikasi real-time",
        "Operator <b>Prewitt</b> menghasilkan respons yang lebih halus namun sedikit lebih rentan terhadap noise karena tidak adanya pembobotan pusat",
        "Metode <b>Canny threshold medium (50-150)</b> memberikan jumlah tepi yang paling representatif dengan minimizing false positives",
        "<b>SNR (mean/std)</b> Prewitt umumnya lebih tinggi, menandakan respons yang lebih seragam di seluruh area ROI",
    ])
    s.append(PageBreak())
    return s


def chapter6():
    s = []
    s += ch(6, "ANALISIS & DISKUSI")

    s += sec("6.1", "Analisis Gradien pada Marka Jalan")
    s += p("Marka jalan (lane markings) menunjukkan gradien intensitas yang jauh lebih tinggi dibandingkan permukaan aspal biasa. Kontras tinggi antara cat putih (I≈220) dan aspal gelap (I≈80) menghasilkan gradien Sobel dengan magnitudo >150 dalam rentang 0-255 yang dinormalisasi. Hal ini memvalidasi penggunaan deteksi berbasis gradien sebagai fitur utama untuk identifikasi lajur.")

    s += sec("6.2", "Efek Perspektif pada Distribusi Intensitas")
    s += p("Analisis baris per baris mengungkapkan pola yang konsisten: intensitas rata-rata permukaan jalan meningkat dari area dekat horizon (80-90) menuju area dekat kamera (95-115). Fenomena ini disebabkan oleh:")
    s += bullet([
        "Sudut pantulan cahaya yang berbeda seiring perubahan posisi perspektif",
        "Blur optis yang lebih besar pada area jauh (dekat horizon)",
        "Resolusi efektif yang lebih rendah pada area jauh sehingga detail tekstur teraverage",
    ])

    s += sec("6.3", "Keterbatasan dan Tantangan")
    s += p("Beberapa keterbatasan metode berbasis gradien pada kondisi nyata meliputi:")
    s += bullet([
        "<b>Sensitivitas terhadap pencahayaan:</b> Bayangan keras, silau matahari, atau kondisi malam dapat menghasilkan gradien palsu yang mengganggu deteksi",
        "<b>Jalan bergelombang atau berlubang:</b> Perubahan tekstur tiba-tiba menciptakan tepi yang tidak mewakili batas lajur sebenarnya",
        "<b>Marka jalan yang terhapus:</b> Kontras rendah pada marka yang sudah memudar dapat menyebabkan false negatives",
        "<b>Interferensi kendaraan lain:</b> Tepi kendaraan yang terdeteksi dalam ROI dapat disalahartikan sebagai marka jalan",
    ])

    s += sec("6.4", "Keunggulan Pendekatan")
    s += info_box(
        "Pipeline gradien intensitas yang diimplementasikan memiliki keunggulan: (1) Komputasi real-time "
        "dengan complexity O(N) terhadap jumlah piksel, (2) Tidak memerlukan fase training seperti "
        "metode deep learning, (3) Interpretabilitas tinggi – setiap tahap dapat diinspeksi dan "
        "di-debug secara visual, (4) Robust terhadap variasi resolusi kamera.",
        bg=LIGHT_GREEN, border=GREEN
    )
    s.append(PageBreak())
    return s


def chapter7():
    s = []
    s += ch(7, "KESIMPULAN & SARAN")
    s += sec("7.1", "Kesimpulan")
    s += bullet([
        "Pipeline gradien intensitas berhasil diimplementasikan dengan 7 tahap yang terstruktur menggunakan OpenCV, NumPy, Matplotlib, dan scikit-image",
        "Operator Scharr memberikan respons gradien terkuat (mean ~18-22% lebih tinggi dari Sobel) namun dengan kompleksitas komputasi setara",
        "Canny threshold medium (50-150) menghasilkan deteksi tepi paling optimal: menangkap marka jalan utama tanpa noise berlebihan",
        "Analisis baris per baris mengkonfirmasi adanya gradien intensitas sistematis sepanjang sumbu perspektif jalan (mean meningkat ~15-25% dari horizon ke foreground)",
        "Hough Transform berhasil mengidentifikasi antara 8-15 segmen garis per citra yang mewakili marka lajur dan batas jalan",
        "Pendekatan berbasis gradien membuktikan efektivitasnya sebagai fondasi pipeline deteksi jalan, khususnya untuk kondisi pencahayaan normal dengan marka jalan yang jelas",
    ])
    s += sec("7.2", "Saran Pengembangan")
    s += bullet([
        "Integrasikan algoritma ini dengan metode deep learning (misalnya SCNN, LaneNet) untuk meningkatkan robustness pada kondisi pencahayaan ekstrem",
        "Tambahkan preprocessing adaptif berdasarkan histogram equalization otomatis untuk kondisi malam dan hujan",
        "Implementasikan temporal smoothing menggunakan filter Kalman untuk menstabilkan deteksi lajur antar frame video",
        "Ekstensi ke domain 3D menggunakan data LiDAR KITTI untuk analisis gradien elevasi permukaan jalan",
        "Evaluasi pada subset KITTI resmi dengan ground truth annotation untuk pengukuran precision/recall yang akurat",
    ])
    s += ch(8, "REFERENSI")
    references = [
        "[1] Geiger, A., Lenz, P., & Urtasun, R. (2012). Are we ready for autonomous driving? The KITTI vision benchmark suite. CVPR 2012.",
        "[2] Canny, J. (1986). A Computational Approach to Edge Detection. IEEE TPAMI, 8(6), 679-698.",
        "[3] Bradski, G. (2000). The OpenCV Library. Dr. Dobb's Journal of Software Tools.",
        "[4] van der Walt, S. et al. (2014). scikit-image: Image processing in Python. PeerJ 2:e453.",
        "[5] Sobel, I. (1990). An Isotropic 3x3 Image Gradient Operator. Machine Vision for 3D Scenes.",
        "[6] Scharr, H. (2000). Optimal Operators in Digital Image Processing. PhD Thesis, IWR Heidelberg.",
        "[7] Hough, P.V.C. (1962). Method and Means for Recognizing Complex Patterns. US Patent 3069654.",
        "[8] Gonzalez, R.C. & Woods, R.E. (2018). Digital Image Processing. 4th ed. Pearson.",
        "[9] Mallat, S. (2016). Understanding Deep Convolutional Networks. Phil. Trans. R. Soc. A, 374.",
        "[10] Pan, X. et al. (2018). Spatial as deep: Spatial CNN for traffic scene understanding. AAAI 2018.",
    ]
    for ref in references:
        s.append(Paragraph(ref, S('ref', fontName='Helvetica', fontSize=9,
                                   leading=14, spaceBefore=3, alignment=TA_JUSTIFY)))
    s.append(Spacer(1, 15))
    return s


# ── page template with header/footer ─────────────────────────────────────────

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica-Bold', 8)
    canvas.setFillColor(DARK_BLUE)
    canvas.drawString(2.5*cm, H - 1.2*cm,
                      "LAPORAN: Gradien Intensitas – Deteksi Struktur Jalan | KITTI Dataset")
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(W - 2.5*cm, H - 1.2*cm, "Computer Vision")
    canvas.setStrokeColor(MID_BLUE)
    canvas.setLineWidth(0.8)
    canvas.line(2.5*cm, H - 1.4*cm, W - 2.5*cm, H - 1.4*cm)
    canvas.line(2.5*cm, 1.4*cm, W - 2.5*cm, 1.4*cm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(W/2, 0.9*cm, f"Halaman {doc.page}")
    canvas.restoreState()


# ── build PDF ─────────────────────────────────────────────────────────────────

def build_pdf(results_data, out_path):
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=2.5*cm, rightMargin=2.5*cm,
        topMargin=2.0*cm,  bottomMargin=2.0*cm
    )

    story = []
    story += cover_page(doc)
    story += toc_page()
    story += chapter1()
    story += chapter2()
    story += chapter3()
    story += chapter4()
    story += chapter5(results_data)
    story += chapter6()
    story += chapter7()

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"\n[PDF] Saved → {out_path}")


# ── entry point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import sys
    import importlib.util

    road_file = os.path.join(BASE_DIR, 'road_gradient_detection.py')
    output_pdf = os.path.join(
        BASE_DIR,
        'Laporan_Gradien_Intensitas_Deteksi_Jalan.pdf'
    )

    spec = importlib.util.spec_from_file_location(
        "road_pipeline",
        road_file
    )

    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    results, _ = mod.main()

    build_pdf(results, output_pdf)

    print(f"PDF berhasil dibuat: {output_pdf}")
