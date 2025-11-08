# utils.py
import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from sklearn.cluster import KMeans

def extract_palette_from_image_pil(image_pil, n_colors=5):
    img = image_pil.convert('RGB').resize((200,200))
    arr = np.array(img).reshape(-1,3)
    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(arr)
    centers = kmeans.cluster_centers_.astype(int)
    hex_colors = ['#%02x%02x%02x' % tuple(c) for c in centers]
    return hex_colors

def create_color_blocks_html(palette):
    html = "<div style='display:flex;gap:6px;'>"
    for c in palette:
        html += f"<div style='width:80px;height:80px;background:{c};border-radius:6px;border:1px solid #ddd' title='{c}'></div>"
    html += "</div>"
    return html

def render_simple_mockup(title, subtitle, palette, size=(800,1120), font_paths=None):
    bg = palette[0] if palette else "#FFFFFF"
    accent = palette[1] if len(palette) > 1 else "#000000"
    img = Image.new('RGB', size, bg)
    draw = ImageDraw.Draw(img)
    w, h = size
    try:
        fhead = ImageFont.load_default()
        fbody = ImageFont.load_default()
    except Exception:
        fhead = fbody = ImageFont.load_default()
    draw.text((40,40), title, font=fhead, fill=accent)
    draw.text((40,120), subtitle, font=fbody, fill=accent)
    return img

def generate_mockup(event_name, theme, base_color):
    """
    Generates a simple poster mockup image with event name and theme and saves it to assets/mockup.png
    base_color can be a hex string (e.g. '#ff0000') or a tuple.
    """
    # If base_color is hex string, convert to RGB tuple
    if isinstance(base_color, str) and base_color.startswith('#') and len(base_color) == 7:
        r = int(base_color[1:3], 16)
        g = int(base_color[3:5], 16)
        b = int(base_color[5:7], 16)
        base = (r, g, b)
    elif isinstance(base_color, tuple) and len(base_color) == 3:
        base = base_color
    else:
        # fallback
        base = (17, 24, 39)

    img = Image.new("RGB", (800, 600), base)
    draw = ImageDraw.Draw(img)
    text_color = (255, 255, 255)
    try:
        font_title = ImageFont.truetype("arial.ttf", 40)
        font_theme = ImageFont.truetype("arial.ttf", 28)
    except:
        font_title = font_theme = ImageFont.load_default()

    # compute bounding boxes using textbbox
    title_bbox = draw.textbbox((0, 0), event_name, font=font_title)
    theme_text = f"Theme: {theme}"
    theme_bbox = draw.textbbox((0, 0), theme_text, font=font_theme)

    w, h = img.size
    title_w = title_bbox[2] - title_bbox[0]
    title_h = title_bbox[3] - title_bbox[1]
    theme_w = theme_bbox[2] - theme_bbox[0]
    theme_h = theme_bbox[3] - theme_bbox[1]

    draw.text(((w - title_w) / 2, h / 2 - 60), event_name, fill=text_color, font=font_title)
    draw.text(((w - theme_w) / 2, h / 2 + 10), theme_text, fill=text_color, font=font_theme)

    os.makedirs("assets", exist_ok=True)
    output_path = os.path.join("assets", "mockup.png")
    img.save(output_path)
    return output_path

# --- Gradient Background Mockup (Enhanced Version) ---
from PIL import ImageColor

def render_simple_mockup_gradient(title, subtitle, palette, size=(800,1120), gradient=True, font_paths=None):
    """
    Enhanced version: Renders a simple mockup with optional gradient background.
    """
    w, h = size

    # --- choose background colors ---
    bg1 = palette[0] if len(palette) > 0 else "#FFFFFF"
    bg2 = palette[1] if len(palette) > 1 else "#CCCCCC"
    accent = palette[2] if len(palette) > 2 else "#000000"

    # --- create gradient background ---
    if gradient:
        img = Image.new("RGB", size)
        top = ImageColor.getrgb(bg1)
        bottom = ImageColor.getrgb(bg2)
        draw = ImageDraw.Draw(img)
        for y in range(h):
            r = int(top[0] + (bottom[0]-top[0]) * y/h)
            g = int(top[1] + (bottom[1]-top[1]) * y/h)
            b = int(top[2] + (bottom[2]-top[2]) * y/h)
            draw.line([(0, y), (w, y)], fill=(r,g,b))
    else:
        img = Image.new('RGB', size, bg1)
        draw = ImageDraw.Draw(img)

    # --- fonts ---
    try:
        fhead = ImageFont.truetype("arial.ttf", 60)
        fbody = ImageFont.truetype("arial.ttf", 36)
    except Exception:
        fhead = fbody = ImageFont.load_default()

    # --- text positioning ---
    draw.text((60, 80), title, font=fhead, fill=accent)
    draw.text((60, 180), subtitle, font=fbody, fill=accent)

    return img
