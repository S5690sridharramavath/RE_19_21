# evaluate.py
import json
from query import answer_question

# Ground-truth question set
QUESTIONS = [
    {
        "id": "Q1",
        "question": "How do I calibrate the vacuum function on the PT-LT100?",
        "answerable": True,
        "expected_keywords": ["calibrate", "vacuum", "pressure", "menu", "timer"]
    },
    {
        "id": "Q2",
        "question": "How do I run a leak test on a blister pack, step by step?",
        "answerable": True,
        "expected_keywords": ["blister", "test", "start", "vacuum", "sample"]
    },
    {
        "id": "Q3",
        "question": "How do I connect an external balance and weigh the sample?",
        "answerable": True,
        "expected_keywords": ["balance", "weigh", "connect", "external"]
    },
    {
        "id": "Q4",
        "question": "How do I replace the vacuum pump filter?",
        "answerable": True,
        "expected_keywords": ["filter", "replace", "pump", "maintenance"]
    },
    {
        "id": "Q5",
        "question": "How do I set up user access control or log in as a user?",
        "answerable": True,
        "expected_keywords": ["user", "login", "access", "password", "level"]
    },
    {
        "id": "Q6",
        "question": "How do I update the instrument firmware over Wi-Fi?",
        "answerable": False,  # Should be unanswerable
        "expected_keywords": []
    },
    {
        "id": "Q7",
        "question": "How do I print a test report?",
        "answerable": None,  # Unknown — let system decide
        "expected_keywords": ["print", "report", "export"]
    },
]

UNANSWERABLE_SIGNAL = "does not cover"

def score_answer(result, q):
    answer = result["answer"].lower()
    scores = {}

    # 1. Answerability detection
    is_unanswerable_response = UNANSWERABLE_SIGNAL in answer
    if q["answerable"] is False:
        scores["unanswerable_correct"] = int(is_unanswerable_response)
    elif q["answerable"] is True:
        scores["unanswerable_correct"] = int(not is_unanswerable_response)
    else:
        scores["unanswerable_correct"] = None

    # 2. Keyword coverage (step completeness proxy)
    if q["expected_keywords"]:
        hits = sum(1 for kw in q["expected_keywords"] if kw in answer)
        scores["keyword_coverage"] = hits / len(q["expected_keywords"])
    else:
        scores["keyword_coverage"] = None

    # 3. Has page citations (grounding check)
    scores["has_citations"] = int("page" in answer.lower() and any(
        f"page {n}" in answer.lower() for n in range(1, 200)
    ))

    # 4. Has numbered steps (structure check)
    scores["has_steps"] = int("step 1" in answer.lower() or "**step" in answer.lower())

    return scores

def run_eval():
    results = []
    print("\n=== EVALUATION ===\n")
    for q in QUESTIONS:
        print(f"[{q['id']}] {q['question'][:60]}...")
        result = answer_question(q["question"])
        scores = score_answer(result, q)
        results.append({"id": q["id"], "scores": scores, "pages": result["source_pages"]})

        print(f"  Citations: {'✓' if scores['has_citations'] else '✗'} | "
              f"Steps: {'✓' if scores['has_steps'] else '✗'} | "
              f"Keyword cov: {scores.get('keyword_coverage', 'N/A')} | "
              f"Unanswerable: {scores.get('unanswerable_correct', 'N/A')}")

    # Summary
    print("\n=== SUMMARY ===")
    answerable_qs = [r for r in results if r["scores"].get("unanswerable_correct") is not None]
    if answerable_qs:
        acc = sum(r["scores"]["unanswerable_correct"] for r in answerable_qs) / len(answerable_qs)
        print(f"Answerability accuracy: {acc:.0%}")

    kw_qs = [r for r in results if r["scores"].get("keyword_coverage") is not None]
    if kw_qs:
        avg_kw = sum(r["scores"]["keyword_coverage"] for r in kw_qs) / len(kw_qs)
        print(f"Avg keyword coverage:   {avg_kw:.0%}")

    cited = sum(1 for r in results if r["scores"]["has_citations"])
    print(f"Responses with citations: {cited}/{len(results)}")

    stepped = sum(1 for r in results if r["scores"]["has_steps"])
    print(f"Responses with steps:     {stepped}/{len(results)}")

    with open("data/eval_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nDetailed results → data/eval_results.json")
