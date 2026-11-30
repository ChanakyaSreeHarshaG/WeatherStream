"""Generate WeatherStream 3-Card Bento Grid System Blueprint.

Cards:
01 / EVENT STREAMING BUS
02 / MEDALLION LAKEHOUSE
03 / SERVING & VISUALIZATION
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

def draw_pill(draw, x, y, text, bg, fg, f, pad_x=12, pad_y=5, radius=6):
    bbox = f.getbbox(text)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw_rounded_rect(draw, [x, y, x + w + pad_x*2, y + h + pad_y*2], radius=radius, fill=bg)
    draw.text((x + pad_x, y + pad_y - bbox[1] + 2), text, fill=fg, font=f)
    return w + pad_x*2

def generate():
    width, height = 2400, 1160
    img = Image.new("RGB", (width, height), "#080C14")
    draw = ImageDraw.Draw(img)

    # ---------------- Subtle Background Grid ----------------
    for x in range(0, width, 48):
        draw.line([(x, 0), (x, height)], fill=(255, 255, 255, 4), width=1)
    for y in range(0, height, 48):
        draw.line([(0, y), (width, y)], fill=(255, 255, 255, 4), width=1)

    # ---------------- Top Header Bar ----------------
    top_y = 40
    draw.ellipse([80, top_y + 8, 102, top_y + 30], fill="#38BDF8")
    draw.text((118, top_y), "WEATHERSTREAM", fill="#FFFFFF", font=font(30, bold=True))
    draw.text((395, top_y + 2), "// REAL-TIME LAKEHOUSE ARCHITECTURE", fill="#64748B", font=font(24))

    # Top Right Badges
    pills = [
        ("STREAMING ENGINE", "#1E293B", "#38BDF8"),
        ("APACHE KAFKA", "#1E293B", "#F59E0B"),
        ("APACHE SPARK", "#1E293B", "#E11D48"),
        ("DELTA LAKE", "#1E293B", "#10B981"),
        ("POSTGRESQL 16", "#1E293B", "#60A5FA"),
        ("STREAMLIT UI", "#1E293B", "#F43F5E"),
    ]
    px = width - 80
    for txt, bg, fg in reversed(pills):
        f = font(13, bold=True)
        bbox = f.getbbox(txt)
        bw = bbox[2] - bbox[0] + 24
        draw_rounded_rect(draw, [px - bw, top_y + 4, px, top_y + 36], radius=6, fill=bg)
        draw.text((px - bw + 12, top_y + 11), txt, fill=fg, font=f)
        px -= (bw + 10)

    # =========================================================================
    # 3-CARD BENTO GRID LAYOUT
    # =========================================================================
    grid_y0 = 110
    card_h = 920
    gap = 35
    col_w = (width - 160 - gap * 2) // 3

    # Connecting horizontal arrows between cards
    arr1_x = 80 + col_w + gap // 2
    arr2_x = 80 + col_w * 2 + gap + gap // 2
    arr_y = grid_y0 + card_h // 2

    # ---------------- BENTO 1: STREAMING INGESTION BUS (Left) ----------------
    b1_x = 80
    draw_rounded_rect(draw, [b1_x, grid_y0, b1_x + col_w, grid_y0 + card_h], radius=18, fill="#0D1321", outline="#1E293B", width=2)
    draw_rounded_rect(draw, [b1_x, grid_y0, b1_x + col_w, grid_y0 + 8], radius=4, fill="#38BDF8")

    # Card Title
    draw.text((b1_x + 32, grid_y0 + 35), "01", fill="#38BDF8", font=font(30, bold=True, mono=True))
    draw.text((b1_x + 90, grid_y0 + 38), "EVENT STREAMING BUS", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((b1_x + 32, grid_y0 + 82), "Decoupled Async Ingestion & Live Buffering", fill="#94A3B8", font=font(16))

    # Inner Micro-card: External Data Sources
    s1_y = grid_y0 + 130
    draw_rounded_rect(draw, [b1_x + 28, s1_y, b1_x + col_w - 28, s1_y + 205], radius=12, fill="#121A2C", outline="#253553", width=1)
    draw.text((b1_x + 48, s1_y + 20), "TELEMETRY DATA SOURCES", fill="#64748B", font=font(13, bold=True))
    
    draw.text((b1_x + 48, s1_y + 54), "• Open-Meteo REST API", fill="#F8FAFC", font=font(19, bold=True))
    draw.text((b1_x + 68, s1_y + 88), "Hourly weather dynamics (Temp, Wind, Radiation)", fill="#94A3B8", font=font(14))
    
    draw.text((b1_x + 48, s1_y + 124), "• OpenAQ v3 Global API", fill="#F8FAFC", font=font(19, bold=True))
    draw.text((b1_x + 68, s1_y + 158), "Real-time air pollutants (PM2.5, PM10, O3, NO2, CO)", fill="#94A3B8", font=font(14))

    # Rate Limiter Chip
    rl_y = s1_y + 225
    draw_rounded_rect(draw, [b1_x + 28, rl_y, b1_x + col_w - 28, rl_y + 65], radius=10, fill="#121A2C", outline="#253553", width=1)
    draw.text((b1_x + 48, rl_y + 22), "Ingestion Engine: Python 3.15 + Token Bucket Rate Limiter", fill="#38BDF8", font=font(15, bold=True))

    # Arrow Down
    draw.polygon([(b1_x + col_w//2 - 12, rl_y + 85), (b1_x + col_w//2 + 12, rl_y + 85), (b1_x + col_w//2, rl_y + 110)], fill="#38BDF8")

    # Inner Micro-card: Apache Kafka Broker
    k_y = rl_y + 130
    draw_rounded_rect(draw, [b1_x + 28, k_y, b1_x + col_w - 28, k_y + 320], radius=12, fill="#121A2C", outline="#3B82F6", width=2)
    draw.ellipse([b1_x + 48, k_y + 26, b1_x + 64, k_y + 42], fill="#10B981")
    draw.text((b1_x + 76, k_y + 22), "APACHE KAFKA BROKER (KRaft Mode)", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((b1_x + 48, k_y + 64), "Decoupled Event Streaming Topics:", fill="#94A3B8", font=font(15, bold=True))
    
    topics = [
        ("weather.raw.stream", "Partitioned by geo_hash"),
        ("airquality.raw.stream", "Partitioned by station_id"),
        ("system.dlq", "Dead-letter queue for corrupted payloads"),
    ]
    ty = k_y + 100
    for tname, tdesc in topics:
        draw_rounded_rect(draw, [b1_x + 48, ty, b1_x + col_w - 48, ty + 46], radius=8, fill="#1B273F")
        draw.text((b1_x + 64, ty + 12), tname, fill="#38BDF8", font=font(14, bold=True, mono=True))
        draw.text((b1_x + 360, ty + 14), tdesc, fill="#64748B", font=font(13))
        ty += 56

    draw.text((b1_x + 48, k_y + 278), "• Sub-second latency buffering & load decoupling", fill="#10B981", font=font(14, bold=True))

    # ---------------- BENTO 2: MEDALLION LAKEHOUSE ENGINE (Center Hero) ----------------
    b2_x = b1_x + col_w + gap
    draw_rounded_rect(draw, [b2_x, grid_y0, b2_x + col_w, grid_y0 + card_h], radius=18, fill="#0D1321", outline="#1E293B", width=2)
    draw_rounded_rect(draw, [b2_x, grid_y0, b2_x + col_w, grid_y0 + 8], radius=4, fill="#10B981")

    # Card Title
    draw.text((b2_x + 32, grid_y0 + 35), "02", fill="#10B981", font=font(30, bold=True, mono=True))
    draw.text((b2_x + 90, grid_y0 + 38), "MEDALLION LAKEHOUSE", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((b2_x + 32, grid_y0 + 82), "Powered by Apache Spark (PySpark) & Delta Lake", fill="#94A3B8", font=font(16))

    # 3 Layers Stack
    med_y = grid_y0 + 130
    med_h = 200

    # 1. BRONZE LAYER
    draw_rounded_rect(draw, [b2_x + 28, med_y, b2_x + col_w - 28, med_y + med_h], radius=12, fill="#141E33", outline="#B45309", width=2)
    draw_pill(draw, b2_x + 48, med_y + 20, "BRONZE", "#78350F", "#FEF3C7", font(14, bold=True), pad_x=12, pad_y=5, radius=6)
    draw.text((b2_x + 165, med_y + 22), "Raw Immutable Landing (Parquet)", fill="#FFFFFF", font=font(19, bold=True))
    draw.text((b2_x + 48, med_y + 70), "• Exact raw sensor events stored in partitioned Parquet format", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y + 104), "• Ingestion timestamp envelopes with full audit traceability", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y + 138), "• Zero transformation — preserves original source data fidelity", fill="#8B949E", font=font(14))

    # Spark Arrow Down 1
    sp1_y = med_y + med_h + 12
    draw.text((b2_x + col_w//2 - 160, sp1_y), "▼  APACHE SPARK VALIDATION & JOINS  ▼", fill="#38BDF8", font=font(14, bold=True))

    # 2. SILVER LAYER
    med_y2 = sp1_y + 36
    draw_rounded_rect(draw, [b2_x + 28, med_y2, b2_x + col_w - 28, med_y2 + med_h], radius=12, fill="#141E33", outline="#475569", width=2)
    draw_pill(draw, b2_x + 48, med_y2 + 20, "SILVER", "#334155", "#F1F5F9", font(14, bold=True), pad_x=12, pad_y=5, radius=6)
    draw.text((b2_x + 155, med_y2 + 22), "Cleansed & Harmonized Delta (ACID)", fill="#FFFFFF", font=font(19, bold=True))
    draw.text((b2_x + 48, med_y2 + 70), "• Gate 2 range validation & physics boundary checks (Pydantic)", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y2 + 104), "• Haversine spatial cross-join (air sensors matched to weather)", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y2 + 138), "• Delta Lake ACID MERGE INTO (stateful deduplication & upserts)", fill="#8B949E", font=font(14))

    # Spark Arrow Down 2
    sp2_y = med_y2 + med_h + 12
    draw.text((b2_x + col_w//2 - 150, sp2_y), "▼  APACHE SPARK AGGREGATIONS  ▼", fill="#F59E0B", font=font(14, bold=True))

    # 3. GOLD LAYER
    med_y3 = sp2_y + 36
    draw_rounded_rect(draw, [b2_x + 28, med_y3, b2_x + col_w - 28, med_y3 + med_h], radius=12, fill="#141E33", outline="#D97706", width=2)
    draw_pill(draw, b2_x + 48, med_y3 + 20, "GOLD", "#854D0E", "#FEF08A", font(14, bold=True), pad_x=12, pad_y=5, radius=6)
    draw.text((b2_x + 145, med_y3 + 22), "Business-Ready Analytical Marts", fill="#FFFFFF", font=font(19, bold=True))
    draw.text((b2_x + 48, med_y3 + 70), "• US EPA Air Quality Index (AQI/AQHI) computation models", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y3 + 104), "• Hourly weather-pollution correlation matrix aggregates", fill="#CBD5E1", font=font(15))
    draw.text((b2_x + 48, med_y3 + 138), "• Optimized with Delta Lake Z-ORDER for sub-second scans", fill="#8B949E", font=font(14))

    # ---------------- BENTO 3: REAL-TIME SERVING & UI (Right) ----------------
    b3_x = b2_x + col_w + gap
    draw_rounded_rect(draw, [b3_x, grid_y0, b3_x + col_w, grid_y0 + card_h], radius=18, fill="#0D1321", outline="#1E293B", width=2)
    draw_rounded_rect(draw, [b3_x, grid_y0, b3_x + col_w, grid_y0 + 8], radius=4, fill="#F59E0B")

    # Card Title
    draw.text((b3_x + 32, grid_y0 + 35), "03", fill="#F59E0B", font=font(30, bold=True, mono=True))
    draw.text((b3_x + 90, grid_y0 + 38), "SERVING & VISUALIZATION", fill="#FFFFFF", font=font(24, bold=True))
    draw.text((b3_x + 32, grid_y0 + 82), "Live PostgreSQL Sync & Interactive Dashboard", fill="#94A3B8", font=font(16))

    # PostgreSQL Relational Serving Box
    pg_y = grid_y0 + 130
    draw_rounded_rect(draw, [b3_x + 28, pg_y, b3_x + col_w - 28, pg_y + 205], radius=12, fill="#121A2C", outline="#2563EB", width=2)
    draw.text((b3_x + 48, pg_y + 20), "POSTGRESQL 16 SERVING LAYER", fill="#60A5FA", font=font(19, bold=True))
    draw.text((b3_x + 48, pg_y + 64), "• Spark JDBC push to PostgreSQL curated tables", fill="#CBD5E1", font=font(15))
    draw.text((b3_x + 48, pg_y + 100), "• Ingestion checkpoints & pipeline watermarks", fill="#CBD5E1", font=font(15))
    draw.text((b3_x + 48, pg_y + 136), "• Station metadata registry & analytical marts", fill="#CBD5E1", font=font(15))
    draw.text((b3_x + 48, pg_y + 170), "• Sub-second indexed query responses", fill="#10B981", font=font(14, bold=True))

    # Arrow Down to Streamlit
    draw.polygon([(b3_x + col_w//2 - 12, pg_y + 225), (b3_x + col_w//2 + 12, pg_y + 225), (b3_x + col_w//2, pg_y + 250)], fill="#F59E0B")

    # Streamlit Hero Interface Box
    st_y = pg_y + 270
    draw_rounded_rect(draw, [b3_x + 28, st_y, b3_x + col_w - 28, st_y + 400], radius=12, fill="#141E33", outline="#F59E0B", width=2)
    
    draw.ellipse([b3_x + 48, st_y + 26, b3_x + 64, st_y + 42], fill="#10B981")
    draw.text((b3_x + 76, st_y + 22), "STREAMLIT DASHBOARD (LIVE UI)", fill="#FFFFFF", font=font(20, bold=True))
    draw.text((b3_x + 48, st_y + 64), "Operational Telemetry Cockpit:", fill="#F59E0B", font=font(15, bold=True))

    st_feats = [
        ("Real-Time Telemetry Gauges", "Live US EPA AQI status (Good to Hazardous)"),
        ("Dual Trend Visualizer", "Continuous temperature vs PM2.5 smog curves"),
        ("Regional Comparison", "Inter-city cross benchmark (Delhi, London, NYC)"),
        ("Pipeline Heartbeat", "Live broker & PostgreSQL sync telemetry"),
        ("Sub-Second Querying", "Direct connection to indexed PostgreSQL marts"),
    ]
    sf_y = st_y + 102
    for fname, fdesc in st_feats:
        draw_rounded_rect(draw, [b3_x + 48, sf_y, b3_x + col_w - 48, sf_y + 46], radius=6, fill="#1A253D")
        draw.text((b3_x + 64, sf_y + 12), "• " + fname, fill="#F8FAFC", font=font(14, bold=True))
        draw.text((b3_x + 290, sf_y + 13), fdesc, fill="#94A3B8", font=font(13))
        sf_y += 56

    # ---------------- Subtle Bottom Footer Bar ----------------
    bar_y = height - 85
    draw_rounded_rect(draw, [80, bar_y, width - 80, bar_y + 55], radius=10, fill="#101726", outline="#1E293B", width=1)
    
    footer_stats = [
        ("End-to-End Latency:", "< 1.5s Real-Time Streaming"),
        ("Engine & Compute:", "Apache Spark (PySpark) + Kafka KRaft"),
        ("Storage Reliability:", "Delta Lake ACID + PostgreSQL 16"),
        ("Quality & Tests:", "48 Automated Tests (86% Coverage)"),
        ("Infrastructure Cost:", "$0.00 Free Tier (Zero Cloud Bill)"),
    ]
    fx = 110
    for flabel, fval in footer_stats:
        draw.text((fx, bar_y + 18), flabel, fill="#64748B", font=font(14, bold=True))
        draw.text((fx + font(14, bold=True).getbbox(flabel)[2] + 8, bar_y + 18), fval, fill="#38BDF8", font=font(14, bold=True))
        fx += 455

    # Save output to both names
    out_path = ASSETS_DIR / "weatherstream_architecture.png"
    img.save(out_path, "PNG", dpi=(300, 300))
    bento_path = ASSETS_DIR / "weatherstream_architecture_bento.png"
    img.save(bento_path, "PNG", dpi=(300, 300))
    print(f"Generated: {out_path} and {bento_path}")

generate()
