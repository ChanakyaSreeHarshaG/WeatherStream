"""Generate WeatherStream architecture diagram with prominent Apache Spark and clean Dashboard-only Consume column.

User Feedback:
1. Make Apache Spark prominent and unmistakable!
2. Under Consume: NO Machine Learning. Only the Streamlit Dashboard ('we just used the dashboard thats it').
3. Keep the clean GitHub-style Medallion cylinder layout matching their reference image.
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

def draw_dashed_rect(draw, xy, fill=None, outline="#4B5563", width=2, dash_len=12, gap_len=8):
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
    """Draw a classic 3D database disk cylinder matching reference."""
    cap_h = int(h * 0.28)
    draw.ellipse([x, y + h - cap_h, x + w, y + h], fill=body_fill, outline=outline_col, width=2)
    draw.rectangle([x, y + cap_h // 2, x + w, y + h - cap_h // 2], fill=body_fill)
    draw.line([(x, y + cap_h // 2), (x, y + h - cap_h // 2)], fill=outline_col, width=2)
    draw.line([(x + w, y + cap_h // 2), (x + w, y + h - cap_h // 2)], fill=outline_col, width=2)
    
    ring1_y = y + int(h * 0.44)
    draw.arc([x, ring1_y - cap_h // 2, x + w, ring1_y + cap_h // 2], 0, 180, fill=outline_col, width=2)
    ring2_y = y + int(h * 0.68)
    draw.arc([x, ring2_y - cap_h // 2, x + w, ring2_y + cap_h // 2], 0, 180, fill=outline_col, width=2)
    draw.ellipse([x, y, x + w, y + cap_h], fill=top_fill, outline=outline_col, width=2)

def draw_folder_icon(draw, x, y, w, h, fill="#EAB308", outline="#CA8A04"):
    """Draw golden folder icon."""
    tab_w = int(w * 0.42)
    tab_h = int(h * 0.26)
    draw_rounded_rect(draw, [x, y, x + tab_w, y + tab_h + 4], radius=4, fill=outline)
    draw_rounded_rect(draw, [x, y + tab_h - 2, x + w, y + h], radius=6, fill=fill, outline=outline, width=2)

def draw_dashboard_monitor(draw, x, y, w, h, fill="#F59E0B"):
    """Draw a prominent dashboard monitor icon."""
    # Monitor screen
    draw_rounded_rect(draw, [x, y, x + w, y + h - 16], radius=8, fill="#161B22", outline=fill, width=3)
    # Stand neck & base
    draw.rectangle([x + w // 2 - 6, y + h - 16, x + w // 2 + 6, y + h - 4], fill=fill)
    draw_rounded_rect(draw, [x + w // 2 - 25, y + h - 6, x + w // 2 + 25, y + h], radius=3, fill=fill)
    
    # Inner dashboard visual (line chart + bars)
    # Line chart curve inside screen
    lx0, ly0 = x + 14, y + 26
    lw, lh = w - 28, h - 54
    # 3 colored bars on left
    draw.rectangle([lx0 + 6, ly0 + lh - 18, lx0 + 16, ly0 + lh], fill="#38BDF8")
    draw.rectangle([lx0 + 22, ly0 + lh - 28, lx0 + 32, ly0 + lh], fill="#10B981")
    draw.rectangle([lx0 + 38, ly0 + lh - 40, lx0 + 48, ly0 + lh], fill="#F59E0B")
    # Mini trend line
    pts = [(lx0 + 58, ly0 + lh - 12), (lx0 + 72, ly0 + lh - 32), (lx0 + 86, ly0 + lh - 22), (lx0 + 100, ly0 + lh - 42)]
    for idx in range(len(pts) - 1):
        draw.line([pts[idx], pts[idx+1]], fill="#F43F5E", width=3)
        draw.ellipse([pts[idx][0]-3, pts[idx][1]-3, pts[idx][0]+3, pts[idx][1]+3], fill="#F43F5E")
    draw.ellipse([pts[-1][0]-3, pts[-1][1]-3, pts[-1][0]+3, pts[-1][1]+3], fill="#F43F5E")

def draw_thick_arrow(draw, x0, y, x1, color="#1D4ED8", thickness=20, head_len=28):
    shaft_y0 = y - thickness // 2
    shaft_y1 = y + thickness // 2
    arrow_shaft_end = x1 - head_len
    draw.rectangle([x0, shaft_y0, arrow_shaft_end, shaft_y1], fill=color)
    draw.polygon([
        (arrow_shaft_end, y - thickness - 6),
        (x1, y),
        (arrow_shaft_end, y + thickness + 6)
    ], fill=color)


def generate():
    width, height = 2400, 1360
    img = Image.new("RGB", (width, height), "#0D1117")
    draw = ImageDraw.Draw(img)

    # ---------------- Header at Very Top ----------------
    draw.text((width // 2 - 120, 35), "Architecture", fill="#FFFFFF", font=font(34, bold=True))

    # Master Alignment: Arrow Y-axis level across the whole diagram
    arrow_y = 350

    # ---------------- 1. SOURCES (Left Column) ----------------
    src_x0 = 80
    src_w = 340
    src_title_y = 115
    
    draw.text((src_x0 + src_w // 2 - 50, src_title_y), "Sources", fill="#FFFFFF", font=font(24, bold=True))

    # Box 1: Open-Meteo
    f1_y = 185
    draw_folder_icon(draw, src_x0 + 115, f1_y, 110, 85, fill="#EAB308", outline="#CA8A04")
    draw.text((src_x0 + src_w // 2 - 65, f1_y + 100), "Open-Meteo", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((src_x0 + src_w // 2 - 82, f1_y + 128), "(Weather Dynamics)", fill="#94A3B8", font=font(16))

    # Box 2: OpenAQ v3
    f2_y = 415
    draw_folder_icon(draw, src_x0 + 115, f2_y, 110, 85, fill="#EAB308", outline="#CA8A04")
    draw.text((src_x0 + src_w // 2 - 58, f2_y + 100), "OpenAQ v3", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((src_x0 + src_w // 2 - 76, f2_y + 128), "(Air Quality Sensors)", fill="#94A3B8", font=font(16))

    # Subtext below Sources
    st_y = 660
    draw.text((src_x0 + 20, st_y), "Objects: JSON / REST APIs", fill="#94A3B8", font=font(16))
    draw.text((src_x0 + 20, st_y + 30), "Interface: Async HTTPX & Polling", fill="#94A3B8", font=font(16))
    draw.text((src_x0 + 20, st_y + 60), "Rate Limit: Token Bucket (DLQ)", fill="#94A3B8", font=font(16))

    # ---------------- 2. MAIN CONTAINER (Data Lakehouse) ----------------
    dw_x0 = 480
    dw_y0 = 130
    dw_w = 1430
    dw_h = 1180

    # Draw dashed bounding rectangle
    draw_dashed_rect(draw, [dw_x0, dw_y0, dw_x0 + dw_w, dw_y0 + dw_h], outline="#4B5563", width=2, dash_len=12, gap_len=8)
    
    # Container title at top center of dashed box
    title_box_w = 420
    tx = dw_x0 + dw_w // 2 - title_box_w // 2
    draw.rectangle([tx, dw_y0 - 18, tx + title_box_w, dw_y0 + 18], fill="#0D1117")
    draw.text((tx + 22, dw_y0 - 14), "Data Lakehouse  (Apache Spark)", fill="#FFFFFF", font=font(22, bold=True))

    # Left Arrow: Sources -> Data Lakehouse Bronze
    draw_thick_arrow(draw, src_x0 + src_w + 10, arrow_y, dw_x0 + 40, color="#1D4ED8", thickness=20, head_len=28)

    # Lakehouse 3 Pillars Setup
    pillar_w = 410
    pillar_gap = 50
    col_x_start = dw_x0 + 35

    # Thin vertical dividing lines between pillars
    div1_x = col_x_start + pillar_w + pillar_gap // 2
    draw.line([(div1_x, dw_y0 + 30), (div1_x, dw_y0 + dw_h - 30)], fill="#21262D", width=2)
    div2_x = div1_x + pillar_w + pillar_gap
    draw.line([(div2_x, dw_y0 + 30), (div2_x, dw_y0 + dw_h - 30)], fill="#21262D", width=2)

    # ---------------- Pillar 1: BRONZE LAYER ----------------
    p1_x = col_x_start
    # Pill Tab at top
    draw_rounded_rect(draw, [p1_x + 30, dw_y0 + 45, p1_x + pillar_w - 30, dw_y0 + 88], radius=6, fill="#78350F", outline="#92400E", width=1)
    draw.text((p1_x + 135, dw_y0 + 54), "Bronze Layer", fill="#FEF3C7", font=font(18, bold=True))

    # Bronze Cylinder
    cyl_w, cyl_h = 130, 110
    draw_cylinder(draw, p1_x + (pillar_w - cyl_w) // 2, dw_y0 + 120, cyl_w, cyl_h,
                  top_fill="#B45309", body_fill="#78350F", outline_col="#F59E0B")

    # Titles below cylinder
    draw.text((p1_x + (pillar_w // 2) - 45, dw_y0 + 250), "Raw Data", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((p1_x + (pillar_w // 2) - 82, dw_y0 + 280), "(Kafka Streams / Landing)", fill="#94A3B8", font=font(15))

    # Spec details
    spec_y = dw_y0 + 335
    line_h = 28
    
    draw.text((p1_x + 25, spec_y), "Object type: Parquet Files / Streams", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h + 12

    draw.text((p1_x + 25, spec_y), "Load:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• Apache Kafka (KRaft Mode)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• Append-only partitioned landing", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• Sub-second real-time streaming", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p1_x + 25, spec_y), "Transformation:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• No transformation (As-is)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• Audit envelope (Ingestion UTC)", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p1_x + 25, spec_y), "Data Model: Source Payloads (Raw)", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• weather.raw.stream topic", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• airquality.raw.stream topic", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p1_x + 40, spec_y), "• system.dlq (Dead Letter Queue)", fill="#94A3B8", font=font(15))

    # Arrow Bronze -> Silver
    arr1_x0 = p1_x + pillar_w - 10
    arr1_x1 = p1_x + pillar_w + pillar_gap + 10
    draw_thick_arrow(draw, arr1_x0, arrow_y, arr1_x1, color="#1D4ED8", thickness=20, head_len=24)

    # ---------------- Pillar 2: SILVER LAYER (Apache Spark Engine) ----------------
    p2_x = p1_x + pillar_w + pillar_gap
    # Pill Tab at top
    draw_rounded_rect(draw, [p2_x + 30, dw_y0 + 45, p2_x + pillar_w - 30, dw_y0 + 88], radius=6, fill="#334155", outline="#475569", width=1)
    draw.text((p2_x + 140, dw_y0 + 54), "Silver Layer", fill="#F1F5F9", font=font(18, bold=True))

    # Silver Cylinder
    draw_cylinder(draw, p2_x + (pillar_w - cyl_w) // 2, dw_y0 + 120, cyl_w, cyl_h,
                  top_fill="#94A3B8", body_fill="#475569", outline_col="#E2E8F0")

    # Titles below cylinder
    draw.text((p2_x + (pillar_w // 2) - 130, dw_y0 + 250), "Cleansed Standardized Data", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((p2_x + (pillar_w // 2) - 95, dw_y0 + 280), "(PySpark / Delta Lake ACID)", fill="#38BDF8", font=font(15, bold=True))

    # Spec details
    spec_y = dw_y0 + 335
    draw.text((p2_x + 25, spec_y), "Engine: Apache Spark (PySpark)", fill="#38BDF8", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p2_x + 25, spec_y), "Object type: Delta Lake Table", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h + 12

    draw.text((p2_x + 25, spec_y), "Load:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• Apache Spark (PySpark) Jobs", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• ACID MERGE INTO (Upserts)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• Checkpoint Watermarks (PostgreSQL)", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p2_x + 25, spec_y), "Transformation:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• Gate 2 Data Cleansing & Physics Checks", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• Schema Validation (Pydantic v2)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• Haversine Spatial Joins (Nearest Stn)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• UTC Datetime & Unit Normalization", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p2_x + 25, spec_y), "Data Model: Harmonized Tables", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• silver_weather_readings", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• silver_airquality_observations", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p2_x + 40, spec_y), "• station_metadata_registry", fill="#94A3B8", font=font(15))

    # Arrow Silver -> Gold
    arr2_x0 = p2_x + pillar_w - 10
    arr2_x1 = p2_x + pillar_w + pillar_gap + 10
    draw_thick_arrow(draw, arr2_x0, arrow_y, arr2_x1, color="#1D4ED8", thickness=20, head_len=24)

    # ---------------- Pillar 3: GOLD LAYER (Apache Spark Engine) ----------------
    p3_x = p2_x + pillar_w + pillar_gap
    # Pill Tab at top
    draw_rounded_rect(draw, [p3_x + 30, dw_y0 + 45, p3_x + pillar_w - 30, dw_y0 + 88], radius=6, fill="#854D0E", outline="#A16207", width=1)
    draw.text((p3_x + 145, dw_y0 + 54), "Gold Layer", fill="#FEF08A", font=font(18, bold=True))

    # Gold Cylinder
    draw_cylinder(draw, p3_x + (pillar_w - cyl_w) // 2, dw_y0 + 120, cyl_w, cyl_h,
                  top_fill="#FBBF24", body_fill="#B45309", outline_col="#FDE047")

    # Titles below cylinder
    draw.text((p3_x + (pillar_w // 2) - 105, dw_y0 + 250), "Business-Ready Data", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((p3_x + (pillar_w // 2) - 105, dw_y0 + 280), "(Analytical Serving Marts)", fill="#F59E0B", font=font(15, bold=True))

    # Spec details
    spec_y = dw_y0 + 335
    draw.text((p3_x + 25, spec_y), "Engine: Apache Spark (PySpark)", fill="#38BDF8", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p3_x + 25, spec_y), "Object type: PostgreSQL Table / Mart", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h + 12

    draw.text((p3_x + 25, spec_y), "Load:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Apache Spark Hourly Aggregations", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Delta Lake OPTIMIZE & Z-ORDER", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Spark JDBC Sync to PostgreSQL 16", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p3_x + 25, spec_y), "Transformation:", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• US EPA Air Quality Index (AQI/AQHI)", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Weather-Pollution Correlation Matrix", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Multi-city Regional Benchmark Data", fill="#CBD5E1", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• Business Logic & Category Thresholds", fill="#CBD5E1", font=font(15))
    spec_y += line_h + 16

    draw.text((p3_x + 25, spec_y), "Data Model: Star Schema Marts", fill="#E2E8F0", font=font(16, bold=True))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• fact_hourly_environmental_readings", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• dim_monitoring_stations", fill="#94A3B8", font=font(15))
    spec_y += line_h
    draw.text((p3_x + 40, spec_y), "• mart_air_quality_daily_trends", fill="#94A3B8", font=font(15))

    # ---------------- 3. CONSUME (Right Column - DASHBOARD ONLY) ----------------
    con_x0 = dw_x0 + dw_w + 50
    con_w = 340
    con_title_y = 115

    draw.text((con_x0 + con_w // 2 - 55, con_title_y), "Consume", fill="#FFFFFF", font=font(24, bold=True))

    # Right Arrow: Data Lakehouse Gold -> Consume
    draw_thick_arrow(draw, dw_x0 + dw_w + 10, arrow_y, con_x0 + 40, color="#1D4ED8", thickness=20, head_len=28)

    # Hero Streamlit Dashboard Card under Consume
    dash_y = 260
    draw_dashboard_monitor(draw, con_x0 + con_w // 2 - 70, dash_y, 140, 110, fill="#F59E0B")
    
    draw.text((con_x0 + con_w // 2 - 85, dash_y + 130), "Streamlit Dashboard", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((con_x0 + con_w // 2 - 65, dash_y + 160), "(BI & Reporting)", fill="#F59E0B", font=font(16, bold=True))

    # Subtext / Capabilities of the Dashboard
    dash_desc_y = dash_y + 215
    draw.text((con_x0 + 20, dash_desc_y), "Features:", fill="#E2E8F0", font=font(16, bold=True))
    dash_desc_y += 30
    draw.text((con_x0 + 35, dash_desc_y), "• Real-Time Telemetry Monitor", fill="#CBD5E1", font=font(15))
    dash_desc_y += 30
    draw.text((con_x0 + 35, dash_desc_y), "• Interactive EPA AQI Gauges", fill="#CBD5E1", font=font(15))
    dash_desc_y += 30
    draw.text((con_x0 + 35, dash_desc_y), "• 24h Temperature & Smog Trends", fill="#CBD5E1", font=font(15))
    dash_desc_y += 30
    draw.text((con_x0 + 35, dash_desc_y), "• Multi-City Benchmark Comparisons", fill="#CBD5E1", font=font(15))
    dash_desc_y += 30
    draw.text((con_x0 + 35, dash_desc_y), "• Pipeline Heartbeat Telemetry", fill="#CBD5E1", font=font(15))

    dash_desc_y += 45
    draw.text((con_x0 + 20, dash_desc_y), "Serving Layer: PostgreSQL 16", fill="#38BDF8", font=font(15, bold=True))
    dash_desc_y += 28
    draw.text((con_x0 + 20, dash_desc_y), "Access: Sub-second Query Response", fill="#94A3B8", font=font(15))

    # Save output
    out_path = ASSETS_DIR / "weatherstream_architecture.png"
    img.save(out_path, "PNG", dpi=(300, 300))
    print(f"Generated: {out_path}")

generate()
