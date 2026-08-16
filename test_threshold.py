from text_embedding import text_similarity

pairs = [
    ("bag", "college bag"),    
    ("bag", "watch"),         
    ("bag", "glass"),         
    ("bag", "flask"),         
    ("bag", "phone"),         
]

for lost_name, found_name in pairs:
    score = text_similarity(lost_name, found_name)
    print(f"'{lost_name}' vs '{found_name}': {score:.4f}")