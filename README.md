# AI Design Assistant 

AI Design Assistant is a Streamlit app that helps students and designers ideate posters by suggesting layout templates, color palettes, and font pairings from a short event description or a mood image.



##  Features
- Multimodal input: text (event description) + optional mood image
- Palette extraction using KMeans or keyword-based mapping
- Template and font pairing recommendations
- Gradient or image-based mockups with live preview

##  Tech Stack
- Python 3.13+
- Streamlit
- Pillow (PIL)
- scikit-learn (KMeans)
- sentence-transformers (for semantic similarity)

##  Run Locally
```bash
# create virtual environment
python -m venv venv
venv\Scripts\activate

# install dependencies
pip install -r requirements.txt

# run the app
streamlit run app.py

