from matching import match_lost_item

GROUND_TRUTH = {
    3: 3,   
    4: 4,   
    5: 5,   
    6: 6    
}

def run_evaluation():
    correct_top1 = 0
    total = len(GROUND_TRUTH)

    print("=== Evaluation Results ===\n")

    for lost_id, correct_found_id in GROUND_TRUTH.items():
        matches = match_lost_item(lost_id, top_k=5)

        if not matches:
            print(f"Lost #{lost_id}: No matches returned.")
            continue

        top_match = matches[0]
        is_correct = top_match["found_id"] == correct_found_id

        if is_correct:
            correct_top1 += 1

        status = "CORRECT" if is_correct else "WRONG"
        print(f"Lost #{lost_id} -> Predicted Found #{top_match['found_id']} "
              f"(expected #{correct_found_id}) [{status}] "
              f"Hybrid Score: {top_match['hybrid_score']*100:.1f}%")

    accuracy = (correct_top1 / total) * 100
    print(f"\nTop-1 Accuracy: {correct_top1}/{total} = {accuracy:.1f}%")

if __name__ == "__main__":
    run_evaluation()