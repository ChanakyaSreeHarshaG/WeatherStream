"""Generate an ultra-clean, simple, easy-to-understand architecture diagram for WeatherStream.

Principles:
- Minimal text, maximum clarity
- Large, readable typography
- Obvious left-to-right flow: Sources -> Kafka -> Bronze -> Spark -> Silver -> Spark -> Gold -> Dashboard
- No technical wall of text
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = Path("docs/assets")
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

FONT_REGULAR = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_MONO = "C:/Windows/Fonts/consola.ttf"

def font(size: int, bold: bool = False, mono: bool = False):
    p = FONT_MONO if mono else (FONT_BOLD if bold else FONT_REGULAR)
    return ImageFont.truetype(p, size)

def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)

def draw_dashed_rect(draw, xy, fill=None, outline="#334155", width=2, dash_len=14, gap_len=10):
    x0, y0, x1, y1 = xy
    if fill:
        draw.rectangle([x0, y0, x1, y1], fill=fill)
    
    curr_x = x0
    while curr_x < x1:
        end_x = min(curr_x + dash_len, x1)
        draw.line([(curr_x, y0), (end_x, y0)], fill=outline, width=width)
        draw.line([(curr_x, y1), (end_x, y1)], fill=outline, width=width)
        curr_x += dash_len + gap_len
        
    curr_y = y0
    while curr_y < y1:
        end_y = min(curr_y + dash_len, y1)
        draw.line([(x0, curr_y), (x0, end_y)], fill=outline, width=width)
        draw.line([(x1, curr_y), (x1, end_y)], fill=outline, width=width)
        curr_y += dash_len + gap_len

def draw_cylinder(draw, x, y, w, h, top_fill, body_fill, outline_col):
    """Draw a bold, clean 3D database disk cylinder."""
    cap_h = int(h * 0.30)
    # Bottom
    draw.ellipse([x, y + h - cap_h, x + w, y + h], fill=body_fill, outline=outline_col, width=3)
    # Body
    draw.rectangle([x, y + cap_h // 2, x + w, y + h - cap_h // 2], fill=body_fill)
    draw.line([(x, y + cap_h // 2), (x, y + h - cap_h // 2)], fill=outline_col, width=3)
    draw.line([(x + w, y + cap_h // 2), (x + w, y + h - cap_h // 2)], fill=outline_col, width=3)
    
    # Platter ring groove in middle
    ring_y = y + int(h * 0.55)
    draw.arc([x, ring_y - cap_h // 2, x + w, ring_y + cap_h // 2], 0, 180, fill=outline_col, width=3)
    
    # Top lid
    draw.ellipse([x, y, x + w, y + cap_h], fill=top_fill, outline=outline_col, width=3)

def draw_folder(draw, x, y, w, h, fill="#F59E0B", outline="#D97706"):
    tab_w = int(w * 0.45)
    tab_h = int(h * 0.28)
    draw_rounded_rect(draw, [x, y, x + tab_w, y + tab_h + 4], radius=6, fill=outline)
    draw_rounded_rect(draw, [x, y + tab_h - 2, x + w, y + h], radius=8, fill=fill, outline=outline, width=2)

def draw_monitor(draw, x, y, w, h, fill="#F59E0B"):
    # Screen
    draw_rounded_rect(draw, [x, y, x + w, y + h - 18], radius=10, fill="#161B22", outline=fill, width=3)
    # Stand
    draw.rectangle([x + w // 2 - 8, y + h - 18, x + w // 2 + 8, y + h - 4], fill=fill)
    draw_rounded_rect(draw, [x + w // 2 - 30, y + h - 6, x + w // 2 + 30, y + h], radius=4, fill=fill)
    
    # Screen graphics (bars + sparkline)
    sx, sy = x + 18, y + 22
    draw.rectangle([sx, sy + 30, sx + 14, sy + 55], fill="#38BDF8")
    draw.rectangle([sx + 20, sy + 18, sx + 34, sy + 55], fill="#10B981")
    draw.rectangle([sx + 40, sy + 5, sx + 54, sy + 55], fill="#F59E0B")
    
    # Curve
    pts = [(sx + 70, sy + 45), (sx + 88, sy + 20), (sx + 106, sy + 35), (sx + 125, sy + 12)]
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill="#F43F5E", width=4)
        draw.ellipse([pts[i][0]-4, pts[i][1]-4, pts[i][0]+4, pts[i][1]+4], fill="#F43F5E")
    draw.ellipse([pts[-1][0]-4, pts[-1][1]-4, pts[-1][0]+4, pts[-1][1]+4], fill="#F43F5E")

def draw_labeled_arrow(draw, x0, y, x1, label=None, sublabel=None, color="#2563EB"):
    """Draw a clean blue connecting arrow with an optional label badge above it."""
    thickness = 16
    head_len = 24
    shaft_end = x1 - head_len
    draw.rectangle([x0, y - thickness // 2, shaft_end, y + thickness // 2], fill=color)
    draw.polygon([
        (shaft_end, y - thickness - 6),
        (x1, y),
        (shaft_end, y + thickness + 6)
    ], fill=color)

    if label:
        f_lbl = font(15, bold=True)
        bbox = f_lbl.getbbox(label)
        lw = bbox[2] - bbox[0]
        mid_x = (x0 + x1) // 2
        
        # Pill badge above arrow
        draw_rounded_rect(draw, [mid_x - lw // 2 - 10, y - 48, mid_x + lw // 2 + 10, y - 18], radius=6, fill="#1E293B", outline="#3B82F6", width=1)
        draw.text((mid_x - lw // 2, y - 43), label, fill="#38BDF8", font=f_lbl)


def generate():
    width, height = 2400, 1200
    img = Image.new("RGB", (width, height), "#0D1117")
    draw = ImageDraw.Draw(img)

    # ---------------- Big Clean Title at Top ----------------
    draw.text((width // 2 - 160, 40), "System Architecture", fill="#FFFFFF", font=font(36, bold=True))
    draw.text((width // 2 - 250, 88), "End-to-End Real-Time Environmental Data Lakehouse", fill="#8B949E", font=font(20))

    arrow_y = 380

    # ---------------- 1. SOURCES COLUMN ----------------
    src_x = 70
    src_w = 320
    
    # Sources Header Card
    draw_rounded_rect(draw, [src_x, 150, src_x + src_w, 205], radius=8, fill="#161B22", outline="#30363D", width=1)
    draw.text((src_x + 115, 162), "Sources", fill="#FFFFFF", font=font(22, bold=True))

    # Open-Meteo Box
    om_y = 235
    draw_rounded_rect(draw, [src_x, om_y, src_x + src_w, om_y + 150], radius=12, fill="#161B22", outline="#21262D", width=1)
    draw_folder(draw, src_x + 25, om_y + 35, 75, 60, fill="#EAB308", outline="#CA8A04")
    draw.text((src_x + 120, om_y + 35), "Open-Meteo", fill="#FFFFFF", font=font(22, bold=True))
    draw.text((src_x + 120, om_y + 68), "Live Weather Data", fill="#38BDF8", font=font(16, bold=True))
    draw.text((src_x + 120, om_y + 95), "Temp, Wind, Humidity", fill="#8B949E", font=font(14))

    # OpenAQ Box
    oaq_y = 415
    draw_rounded_rect(draw, [src_x, oaq_y, src_x + src_w, oaq_y + 150], radius=12, fill="#161B22", outline="#21262D", width=1)
    draw_folder(draw, src_x + 25, oaq_y + 35, 75, 60, fill="#EAB308", outline="#CA8A04")
    draw.text((src_x + 120, oaq_y + 35), "OpenAQ v3", fill="#FFFFFF", font=font(22, bold=True))
    draw.text((src_x + 120, oaq_y + 68), "Air Quality Sensors", fill="#10B981", font=font(16, bold=True))
    draw.text((src_x + 120, oaq_y + 95), "PM2.5, PM10, Ozone", fill="#8B949E", font=font(14))

    # Simple Sources note at bottom
    draw.text((src_x + 25, 600), "• Ingested via REST APIs", fill="#8B949E", font=font(16))
    draw.text((src_x + 25, 630), "• Token-bucket rate limited", fill="#8B949E", font=font(16))

    # Arrow 1: Sources -> Bronze (Labeled: Apache Kafka)
    draw_labeled_arrow(draw, src_x + src_w + 15, arrow_y, src_x + src_w + 155, label="Apache Kafka", color="#2563EB")

    # ---------------- 2. MEDALLION LAKEHOUSE CONTAINER ----------------
    lh_x = src_x + src_w + 165
    lh_w = 1290
    lh_y0 = 150
    lh_h = 860

    # Clean outer dashed box
    draw_dashed_rect(draw, [lh_x, lh_y0, lh_x + lh_w, lh_y0 + lh_h], outline="#30363D", width=2, dash_len=14, gap_len=8)

    # Box title pill at top center
    tb_w = 360
    draw_rounded_rect(draw, [lh_x + (lh_w - tb_w) // 2, lh_y0 - 20, lh_x + (lh_w + tb_w) // 2, lh_y0 + 20], radius=8, fill="#161B22", outline="#30363D", width=1)
    draw.text((lh_x + (lh_w - tb_w) // 2 + 38, lh_y0 - 14), "Medallion Data Lakehouse", fill="#FFFFFF", font=font(22, bold=True))

    col_w = 340
    col_gap = 100
    start_c_x = lh_x + 45

    # ---------------- PILLAR 1: BRONZE LAYER ----------------
    c1_x = start_c_x
    
    # Bronze Pill Header
    draw_rounded_rect(draw, [c1_x + 40, lh_y0 + 45, c1_x + col_w - 40, lh_y0 + 95], radius=6, fill="#78350F", outline="#B45309", width=1)
    draw.text((c1_x + 95, lh_y0 + 56), "Bronze Layer", fill="#FEF3C7", font=font(20, bold=True))

    # Bronze 3D Cylinder
    draw_cylinder(draw, c1_x + (col_w - 140) // 2, 280, 140, 120, top_fill="#B45309", body_fill="#78350F", outline_col="#F59E0B")

    # Titles
    draw.text((c1_x + col_w // 2 - 55, 430), "Raw Data", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((c1_x + col_w // 2 - 75, 468), "Parquet File Storage", fill="#F59E0B", font=font(16, bold=True))

    # 3 Clean, Simple Bullet Points
    b_y = 525
    draw.text((c1_x + 20, b_y), "• Immutable raw stream landing", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c1_x + 20, b_y), "• Preserves original JSON payloads", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c1_x + 20, b_y), "• Partitioned by arrival timestamp", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c1_x + 20, b_y), "• Audit envelope for traceability", fill="#8B949E", font=font(16))

    # Arrow Bronze -> Silver (Labeled: Apache Spark)
    arr_b_s_x0 = c1_x + col_w + 10
    arr_b_s_x1 = arr_b_s_x0 + col_gap - 20
    draw_labeled_arrow(draw, arr_b_s_x0, arrow_y, arr_b_s_x1, label="Apache Spark", color="#2563EB")

    # ---------------- PILLAR 2: SILVER LAYER ----------------
    c2_x = c1_x + col_w + col_gap

    # Silver Pill Header
    draw_rounded_rect(draw, [c2_x + 40, lh_y0 + 45, c2_x + col_w - 40, lh_y0 + 95], radius=6, fill="#334155", outline="#64748B", width=1)
    draw.text((c2_x + 100, lh_y0 + 56), "Silver Layer", fill="#F1F5F9", font=font(20, bold=True))

    # Silver 3D Cylinder
    draw_cylinder(draw, c2_x + (col_w - 140) // 2, 280, 140, 120, top_fill="#94A3B8", body_fill="#475569", outline_col="#E2E8F0")

    # Titles
    draw.text((c2_x + col_w // 2 - 75, 430), "Cleaned Data", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((c2_x + col_w // 2 - 80, 468), "Delta Lake (ACID)", fill="#38BDF8", font=font(16, bold=True))

    # 3 Clean, Simple Bullet Points
    b_y = 525
    draw.text((c2_x + 20, b_y), "• Cleaned & deduplicated records", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c2_x + 20, b_y), "• Schema validation (Pydantic)", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c2_x + 20, b_y), "• Haversine spatial joins (Weather + AQ)", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c2_x + 20, b_y), "• Standardized UTC timestamps", fill="#8B949E", font=font(16))

    # Arrow Silver -> Gold (Labeled: Apache Spark)
    arr_s_g_x0 = c2_x + col_w + 10
    arr_s_g_x1 = arr_s_g_x0 + col_gap - 20
    draw_labeled_arrow(draw, arr_s_g_x0, arrow_y, arr_s_g_x1, label="Apache Spark", color="#2563EB")

    # ---------------- PILLAR 3: GOLD LAYER ----------------
    c3_x = c2_x + col_w + col_gap

    # Gold Pill Header
    draw_rounded_rect(draw, [c3_x + 40, lh_y0 + 45, c3_x + col_w - 40, lh_y0 + 95], radius=6, fill="#854D0E", outline="#D97706", width=1)
    draw.text((c3_x + 105, lh_y0 + 56), "Gold Layer", fill="#FEF08A", font=font(20, bold=True))

    # Gold 3D Cylinder
    draw_cylinder(draw, c3_x + (col_w - 140) // 2, 280, 140, 120, top_fill="#FBBF24", body_fill="#B45309", outline_col="#FDE047")

    # Titles
    draw.text((c3_x + col_w // 2 - 95, 430), "Analytical Marts", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((c3_x + col_w // 2 - 90, 468), "PostgreSQL Database", fill="#10B981", font=font(16, bold=True))

    # 3 Clean, Simple Bullet Points
    b_y = 525
    draw.text((c3_x + 20, b_y), "• US EPA Air Quality Index (AQI)", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c3_x + 20, b_y), "• Hourly weather-pollution metrics", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c3_x + 20, b_y), "• Synced via Spark JDBC to Postgres", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((c3_x + 20, b_y), "• High-speed query serving layer", fill="#8B949E", font=font(16))

    # Arrow 3: Gold -> Consume
    draw_labeled_arrow(draw, lh_x + lh_w + 10, arrow_y, lh_x + lh_w + 130, label="Live Sync", color="#2563EB")

    # ---------------- 3. CONSUME COLUMN (Dashboard Only) ----------------
    con_x = lh_x + lh_w + 140
    con_w = 340

    # Consume Header Card
    draw_rounded_rect(draw, [con_x, 150, con_x + con_w, 205], radius=8, fill="#161B22", outline="#30363D", width=1)
    draw.text((con_x + 120, 162), "Consume", fill="#FFFFFF", font=font(22, bold=True))

    # Big Monitor Icon
    draw_monitor(draw, con_x + (con_w - 170) // 2, 275, 170, 130, fill="#F59E0B")

    # Titles
    draw.text((con_x + con_w // 2 - 110, 430), "Streamlit Dashboard", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((con_x + con_w // 2 - 85, 468), "Real-Time Visuals", fill="#F59E0B", font=font(16, bold=True))

    # 3 Clean, Simple Bullet Points
    b_y = 525
    draw.text((con_x + 20, b_y), "• Live EPA AQI gauges & status", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((con_x + 20, b_y), "• 24-hour temperature & smog curves", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((con_x + 20, b_y), "• Inter-city regional comparisons", fill="#E2E8F0", font=font(17))
    b_y += 38
    draw.text((con_x + 20, b_y), "• Sub-second real-time queries", fill="#8B949E", font=font(16))

    # ---------------- Simple Bottom Tech Bar ----------------
    bar_y = 1060
    draw_rounded_rect(draw, [src_x, bar_y, width - src_x, bar_y + 80], radius=12, fill="#161B22", outline="#21262D", width=1)

    techs = [
        ("Python 3.15", "#38BDF8"),
        ("Apache Kafka", "#F59E0B"),
        ("Apache Spark (PySpark)", "#E11D48"),
        ("Delta Lake", "#38BDF8"),
        ("PostgreSQL 16", "#60A5FA"),
        ("Streamlit", "#F43F5E"),
        ("Docker Containerized", "#10B981"),
    ]
    cur_tx = src_x + 40
    for name, col in techs:
        draw.ellipse([cur_tx, bar_y + 35, cur_tx + 12, bar_y + 47], fill=col)
        draw.text((cur_tx + 22, bar_y + 28), name, fill="#F1F5F9", font=font(18, bold=True))
        cur_tx += 310

    out_path = ASSETS_DIR / "weatherstream_architecture.png"
    img.save(out_path, "PNG", dpi=(300, 300))
    print(f"Generated: {out_path}")

generate()
