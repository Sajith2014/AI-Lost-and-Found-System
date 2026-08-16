from sentence_transformers import SentenceTransformer, util

_model = SentenceTransformer("all-MiniLM-L6-v2")

def get_text_embedding(text):
    if not text or text.strip() == "":
        text = "no description provided"
    return _model.encode(text, convert_to_tensor=True)

def text_similarity(text1, text2):
    emb1 = get_text_embedding(text1)
    emb2 = get_text_embedding(text2)
    return util.cos_sim(emb1, emb2).item()