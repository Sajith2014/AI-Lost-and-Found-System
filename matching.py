import torch
from database import get_lost_item_by_id, get_all_found_items, get_all_lost_items, get_lost_item_user_id, create_notification
from image_embedding import get_image_embedding
from text_embedding import text_similarity

IMAGE_WEIGHT = 0.6
TEXT_WEIGHT = 0.4
NOTIFY_THRESHOLD = 0.75
CATEGORY_THRESHOLD = 0.5   # minimum name similarity to be considered "the same type of item"


def explain_match(image_sim, text_sim):
    reasons = []

    if image_sim >= 0.75:
        reasons.append(f"Image looks very similar ({image_sim*100:.0f}%)")
    elif image_sim >= 0.5:
        reasons.append(f"Image looks somewhat similar ({image_sim*100:.0f}%)")
    else:
        reasons.append(f"Image does not look similar ({image_sim*100:.0f}%)")

    if text_sim >= 0.75:
        reasons.append(f"Descriptions strongly match ({text_sim*100:.0f}%)")
    elif text_sim >= 0.4:
        reasons.append(f"Descriptions partially match ({text_sim*100:.0f}%)")
    else:
        reasons.append(f"Descriptions do not match well ({text_sim*100:.0f}%)")

    return reasons


def match_lost_item(lost_item_id, top_k=5):
    lost_item = get_lost_item_by_id(lost_item_id)
    if lost_item is None:
        return []

    lost_id, lost_name, lost_desc, lost_loc, lost_image_path = lost_item
    lost_embedding = get_image_embedding(lost_image_path)

    found_items = get_all_found_items()
    results = []

    for found in found_items:
        found_id, found_name, found_desc, found_loc, found_image_path = found

        # Category gate: skip found items whose name doesn't resemble the lost item's name at all
        name_sim = text_similarity(lost_name, found_name)
        if name_sim < CATEGORY_THRESHOLD:
            continue

        try:
            found_embedding = get_image_embedding(found_image_path)
            image_sim = torch.nn.functional.cosine_similarity(lost_embedding, found_embedding).item()
        except Exception as e:
            print(f"Skipping found_id={found_id}, image error: {e}")
            continue

        text_sim = text_similarity(lost_desc, found_desc)
        hybrid_score = (IMAGE_WEIGHT * image_sim) + (TEXT_WEIGHT * text_sim)
        explanation = explain_match(image_sim, text_sim)

        results.append({
            "found_id": found_id,
            "found_name": found_name,
            "found_desc": found_desc,
            "found_loc": found_loc,
            "image_path": found_image_path,
            "image_similarity": round(image_sim, 4),
            "text_similarity": round(text_sim, 4),
            "hybrid_score": round(hybrid_score, 4),
            "explanation": explanation
        })

    results.sort(key=lambda x: x["hybrid_score"], reverse=True)
    return results[:top_k]


def check_for_notification(found_item_id, found_name, found_desc, found_image_path, found_by_user_id=None):
    try:
        found_embedding = get_image_embedding(found_image_path)
    except Exception as e:
        print(f"Cannot check notifications, found image error: {e}")
        return

    lost_items = get_all_lost_items()
    best_score = 0
    best_lost_id = None

    for lost in lost_items:
        lost_id, lost_name, lost_desc, lost_loc, lost_image_path = lost

        name_sim = text_similarity(lost_name, found_name)
        if name_sim < CATEGORY_THRESHOLD:
            continue

        try:
            lost_embedding = get_image_embedding(lost_image_path)
            image_sim = torch.nn.functional.cosine_similarity(lost_embedding, found_embedding).item()
        except Exception:
            continue

        text_sim = text_similarity(lost_desc, found_desc)
        hybrid_score = (IMAGE_WEIGHT * image_sim) + (TEXT_WEIGHT * text_sim)

        if hybrid_score > best_score:
            best_score = hybrid_score
            best_lost_id = lost_id

    if best_lost_id is not None and best_score >= NOTIFY_THRESHOLD:
        user_id = get_lost_item_user_id(best_lost_id)
        if user_id:
            message = f"Good news! A found item '{found_name}' strongly matches your lost item report ({best_score*100:.1f}% confidence)."
            create_notification(user_id, message, related_user_id=found_by_user_id)
            print(f"Notification created for user_id={user_id}, score={best_score:.2f}")