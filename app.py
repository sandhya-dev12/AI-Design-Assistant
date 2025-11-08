# app.py
import streamlit as st
from PIL import Image
import io, os
from recommender import get_palette_from_keywords, recommend_templates, recommend_font_by_template_tags
from utils import extract_palette_from_image_pil, create_color_blocks_html, render_simple_mockup_gradient, generate_mockup

st.set_page_config(page_title="AI Design Assistant", layout="centered")
st.title("🎨 AI Design Assistant — Layout, Palette & Fonts")
st.write("Type a short event description or upload a mood image. The assistant suggests templates, color palettes, and font pairings.")

# Input
with st.form("main_form"):
    event_name = st.text_input("Event Name", value="Tech Battle 2025")
    description = st.text_area("Short description / keywords", value="tech minimal startup hackathon")
    uploaded_file = st.file_uploader("Upload a mood image (optional)", type=['png','jpg','jpeg'])
    submitted = st.form_submit_button("Generate Suggestions")

if submitted:
    st.info(f"Generating suggestions for **{event_name}**")

    # === Palette ===
    palette = None
    if uploaded_file:
        try:
            image_pil = Image.open(uploaded_file)
            palette = extract_palette_from_image_pil(image_pil, n_colors=4)
            st.write("Palette extracted from uploaded image:")
        except Exception as e:
            st.warning("Could not extract palette from image; falling back to keywords.")
            palette = None

    if not palette:
        palette = get_palette_from_keywords(description)
        st.write("Palette from description keywords:")

    st.markdown(create_color_blocks_html(palette), unsafe_allow_html=True)
    st.write("Hex values:", palette)

    # === Template recommendations ===
    recs = recommend_templates(f"{event_name} {description}", topk=3)
    st.subheader("Template suggestions (top 3)")
    for tpl, score in recs:
        cols = st.columns([1,3])
        # thumbnail if available
        thumb_path = tpl.get('thumbnail')
        if thumb_path and os.path.exists(thumb_path):
            cols[0].image(thumb_path, width=120)
        else:
            cols[0].write("")  # placeholder
        cols[1].markdown(f"**{tpl.get('name')}**  \nTags: {', '.join(tpl.get('tags',[]))}  \nScore: {score:.2f}")

        # === Static Template Thumbnails (fallback or preview section) ===
    st.subheader("🖼️ Template Thumbnails")

    template_images = {
        "Minimal Text-First": "templates/minimal.jpg",
        "Festival Color Splash": "templates/festival.jpg",
        "Academic Poster": "templates/academic.jpg"
    }

    cols = st.columns(3)
    i = 0
    for tname, img_path in template_images.items():
        if os.path.exists(img_path):
            with cols[i]:
                st.image(img_path, caption=tname, use_container_width=True)
        i = (i + 1) % 3

    # === Font recommendation from top template ===
    top_template = recs[0][0]
    fonts = recommend_font_by_template_tags(top_template.get('tags',[]))
    st.subheader("Font pairing suggestion")
    st.write(f"Heading: **{fonts['heading']}**   |   Body: **{fonts['body']}**")
    if fonts.get('desc'):
        st.write("Why:", fonts['desc'])

    # === Mockup generation (render_simple_mockup returns PIL Image) ===
    st.subheader("Quick mockup preview")
    # Use render_simple_mockup (PIL Image) if available in utils
    try:
        pil_mock = render_simple_mockup_gradient(event_name, description, palette, gradient=True)
        buf = io.BytesIO()
        pil_mock.save(buf, format="PNG")
        st.image(buf.getvalue(), caption="Quick mockup", use_container_width=True)
        st.download_button("Download quick mockup (PNG)", data=buf.getvalue(), file_name="mockup_quick.png", mime="image/png")
    except Exception as e:
        st.error("Could not render quick mockup: " + str(e))

    # === Optional: Generate saved mockup file via generate_mockup (saves to assets/) ===
    try:
        saved_path = generate_mockup(event_name, description, palette[0] if palette else "#111111")
        st.write("Saved a version to:", saved_path)
        if os.path.exists(saved_path):
            with open(saved_path, "rb") as f:
                st.download_button("Download saved mockup (PNG)", data=f.read(), file_name="mockup_saved.png", mime="image/png")
    except Exception as e:
        # non-fatal
        st.info("Skipping saved mockup generation: " + str(e))
