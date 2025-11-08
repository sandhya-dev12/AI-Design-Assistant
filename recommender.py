# recommender.py
import json
import os
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Lightweight embedding model
MODEL = SentenceTransformer('all-MiniLM-L6-v2')

# --- Keyword palettes loader (from Phase 2) ---
def load_keyword_palettes(path='data/keyword_palettes.json'):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

KEYWORD_PALETTES = load_keyword_palettes()

def get_palette_from_keywords(keywords):
    if not keywords:
        return None
    words = [w.lower().strip() for w in keywords.split()]
    for w in words:
        if w in KEYWORD_PALETTES:
            return KEYWORD_PALETTES[w]
    # fallback: semantic nearest keyword
    keys = list(KEYWORD_PALETTES.keys())
    emb_keys = MODEL.encode(keys, show_progress_bar=False)
    user_emb = MODEL.encode([keywords], show_progress_bar=False)[0]
    sims = cosine_similarity([user_emb], emb_keys)[0]
    idx = int(np.argmax(sims))
    return KEYWORD_PALETTES[keys[idx]]

# --- Template recommender ---
def load_templates(path='data/templates.json'):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

TEMPLATES = load_templates()

# Precompute template texts and embeddings (name + tags)
_TEMPLATE_TEXTS = [" ".join(t.get('tags',[])) + " " + t.get('name','') for t in TEMPLATES]
_TEMPLATE_EMB = MODEL.encode(_TEMPLATE_TEXTS, show_progress_bar=False)

def recommend_templates(user_text, topk=3):
    if not user_text:
        # return topk first templates with score 0
        return [(TEMPLATES[i], 0.0) for i in range(min(topk, len(TEMPLATES)))]
    user_emb = MODEL.encode([user_text], show_progress_bar=False)[0]
    sims = cosine_similarity([user_emb], _TEMPLATE_EMB)[0]
    idxs = np.argsort(sims)[-topk:][::-1]
    return [(TEMPLATES[int(i)], float(sims[int(i)])) for i in idxs]

# --- Font pairs loader / recommender ---
def load_font_pairs(path='data/font_pairs.csv'):
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

FONT_DF = load_font_pairs()

def recommend_font_by_template_tags(tags):
    # tags: list of strings
    if FONT_DF is None:
        return {"heading": None, "body": None, "desc": ""}
    for t in tags:
        m = FONT_DF[FONT_DF['style'].str.contains(t, case=False, na=False)]
        if not m.empty:
            row = m.iloc[0]
            return {"heading": row['heading'], "body": row['body'], "desc": row['description']}
    # fallback to first row
    row = FONT_DF.iloc[0]
    return {"heading": row['heading'], "body": row['body'], "desc": row['description']}
