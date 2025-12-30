"""
Demo: Competitor Product Selection Pipeline

Demonstrates the X-Ray library with a multi-step competitor selection process.
Uses mock/dummy data to simulate the pipeline described in the assignment.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from xray import XRayTracer


# Mock data
REFERENCE_PRODUCT = {
    "asin": "B0XYZ123",
    "title": "ProBrand Steel Bottle 32oz Insulated",
    "category": "Sports & Outdoors > Water Bottles",
    "price": 29.99,
    "rating": 4.2,
    "reviews": 1247
}

MOCK_SEARCH_RESULTS = [
    {"asin": "B0COMP01", "title": "HydroFlask 32oz Wide Mouth", "price": 44.99, "rating": 4.5, "reviews": 8932},
    {"asin": "B0COMP02", "title": "Yeti Rambler 26oz", "price": 34.99, "rating": 4.4, "reviews": 5621},
    {"asin": "B0COMP03", "title": "Generic Water Bottle", "price": 8.99, "rating": 3.2, "reviews": 45},
    {"asin": "B0COMP04", "title": "Bottle Cleaning Brush Set", "price": 12.99, "rating": 4.6, "reviews": 3421},
    {"asin": "B0COMP05", "title": "Replacement Lid for HydroFlask", "price": 9.99, "rating": 4.1, "reviews": 892},
    {"asin": "B0COMP06", "title": "Water Bottle Carrier Bag with Strap", "price": 15.99, "rating": 4.3, "reviews": 567},
    {"asin": "B0COMP07", "title": "Stanley Adventure Quencher 30oz", "price": 35.00, "rating": 4.3, "reviews": 4102},
    {"asin": "B0COMP08", "title": "Contigo AUTOSEAL Water Bottle", "price": 22.99, "rating": 4.2, "reviews": 2341},
    {"asin": "B0COMP09", "title": "Nalgene Wide Mouth Bottle 32oz", "price": 15.99, "rating": 4.4, "reviews": 1876},
    {"asin": "B0COMP10", "title": "CamelBak Chute Mag Bottle", "price": 18.99, "rating": 4.3, "reviews": 1543},
]


def step_1_generate_keywords(tracer: XRayTracer, product: dict) -> list:
    """Step 1: Generate search keywords (simulated LLM)"""
    with tracer.step("keyword_generation", input_data={
        "product_title": product["title"],
        "category": product["category"]
    }) as step:
        # Simulate LLM keyword generation
        keywords = [
            "stainless steel water bottle insulated",
            "vacuum insulated bottle 32oz",
            "insulated water bottle sports"
        ]

        step.set_output({
            "keywords": keywords,
            "model": "gpt-4-simulated"
        })
        step.set_reasoning(
            "Extracted key product attributes: material (stainless steel), "
            "capacity (32oz), feature (insulated), category (sports/outdoors)"
        )

        return keywords


def step_2_search_candidates(tracer: XRayTracer, keywords: list) -> list:
    """Step 2: Search for candidate products"""
    with tracer.step("candidate_search", input_data={
        "keywords": keywords,
        "limit": 50
    }) as step:
        # Simulate search API call
        candidates = MOCK_SEARCH_RESULTS

        step.set_output({
            "total_results": 2847,
            "candidates_fetched": len(candidates),
            "candidates": candidates
        })
        step.set_reasoning(
            f"Fetched top {len(candidates)} results by relevance; 2847 total matches found in mock database"
        )

        return candidates


def step_3_apply_filters(tracer: XRayTracer, candidates: list, reference: dict) -> list:
    """Step 3: Apply filters to narrow down candidates"""
    # Define filters
    price_min = reference["price"] * 0.5
    price_max = reference["price"] * 2.0
    min_rating = 3.8
    min_reviews = 100

    with tracer.step("apply_filters", input_data={
        "candidates_count": len(candidates),
        "reference_product": reference
    }) as step:
        evaluations = []
        qualified = []

        for candidate in candidates:
            price_passed = price_min <= candidate["price"] <= price_max
            rating_passed = candidate["rating"] >= min_rating
            reviews_passed = candidate["reviews"] >= min_reviews

            evaluation = {
                "asin": candidate["asin"],
                "title": candidate["title"],
                "metrics": {
                    "price": candidate["price"],
                    "rating": candidate["rating"],
                    "reviews": candidate["reviews"]
                },
                "filter_results": {
                    "price_range": {
                        "passed": price_passed,
                        "detail": f"${candidate['price']:.2f} is {'within' if price_passed else 'outside'} ${price_min:.2f}-${price_max:.2f}"
                    },
                    "min_rating": {
                        "passed": rating_passed,
                        "detail": f"{candidate['rating']} {'≥' if rating_passed else '<'} {min_rating}"
                    },
                    "min_reviews": {
                        "passed": reviews_passed,
                        "detail": f"{candidate['reviews']} {'≥' if reviews_passed else '<'} {min_reviews}"
                    }
                },
                "qualified": price_passed and rating_passed and reviews_passed
            }

            evaluations.append(evaluation)

            if evaluation["qualified"]:
                qualified.append(candidate)

        step.add_metadata("filters_applied", {
            "price_range": {"min": price_min, "max": price_max, "rule": "0.5x - 2x of reference price"},
            "min_rating": {"value": min_rating, "rule": "Must be at least 3.8 stars"},
            "min_reviews": {"value": min_reviews, "rule": "Must have at least 100 reviews"}
        })
        step.add_metadata("evaluations", evaluations)

        step.set_output({
            "total_evaluated": len(candidates),
            "passed": len(qualified),
            "failed": len(candidates) - len(qualified)
        })
        step.set_reasoning(
            f"Applied price (${price_min:.2f}-${price_max:.2f}), rating (≥{min_rating}★), "
            f"and review count (≥{min_reviews}) filters to narrow candidates from {len(candidates)} to {len(qualified)}"
        )

        return qualified


def step_4_llm_relevance(tracer: XRayTracer, candidates: list, reference: dict) -> list:
    """Step 4: LLM evaluation to remove false positives"""
    with tracer.step("llm_relevance_evaluation", input_data={
        "candidates_count": len(candidates),
        "reference_product": {
            "asin": reference["asin"],
            "title": reference["title"],
            "category": reference["category"]
        },
        "model": "gpt-4-simulated"
    }) as step:
        # Simulate LLM relevance check
        # Remove obvious accessories/false positives based on keywords
        false_positive_keywords = ["brush", "lid", "replacement", "bag", "carrier", "cleaning"]

        evaluations = []
        true_competitors = []

        for candidate in candidates:
            title_lower = candidate["title"].lower()
            is_false_positive = any(keyword in title_lower for keyword in false_positive_keywords)

            evaluation = {
                "asin": candidate["asin"],
                "title": candidate["title"],
                "is_competitor": not is_false_positive,
                "confidence": 0.95 if not is_false_positive else 0.97,
                "reasoning": "Direct competitor - same product type" if not is_false_positive else "False positive - accessory or related item"
            }

            evaluations.append(evaluation)

            if not is_false_positive:
                true_competitors.append(candidate)

        step.add_metadata("prompt_template",
            "Given the reference product '{title}', determine if each candidate is a true competitor "
            "(same product type) or a false positive (accessory, replacement part, bundle, etc.)"
        )
        step.add_metadata("evaluations", evaluations)

        step.set_output({
            "total_evaluated": len(candidates),
            "confirmed_competitors": len(true_competitors),
            "false_positives_removed": len(candidates) - len(true_competitors)
        })
        step.set_reasoning(
            f"LLM identified and removed {len(candidates) - len(true_competitors)} false positives "
            "(accessories and replacement parts)"
        )

        return true_competitors


def step_5_rank_and_select(tracer: XRayTracer, candidates: list, reference: dict) -> dict:
    """Step 5: Rank candidates and select the best competitor"""
    with tracer.step("rank_and_select", input_data={
        "candidates_count": len(candidates),
        "reference_product": {
            "asin": reference["asin"],
            "title": reference["title"],
            "price": reference["price"],
            "rating": reference["rating"],
            "reviews": reference["reviews"]
        }
    }) as step:
        # Rank by: 1) review count (primary), 2) rating (secondary), 3) price proximity (tertiary)
        max_reviews = max(c["reviews"] for c in candidates) if candidates else 1
        max_rating = 5.0

        ranked = []
        for candidate in candidates:
            # Normalize scores to 0-1
            review_score = candidate["reviews"] / max_reviews
            rating_score = candidate["rating"] / max_rating
            price_diff = abs(candidate["price"] - reference["price"]) / reference["price"]
            price_proximity_score = max(0, 1 - price_diff)

            # Weighted total score
            total_score = (review_score * 0.5) + (rating_score * 0.3) + (price_proximity_score * 0.2)

            ranked.append({
                "candidate": candidate,
                "scores": {
                    "review_count_score": round(review_score, 2),
                    "rating_score": round(rating_score, 2),
                    "price_proximity_score": round(price_proximity_score, 2),
                    "total_score": round(total_score, 2)
                }
            })

        # Sort by total score descending
        ranked.sort(key=lambda x: x["scores"]["total_score"], reverse=True)

        # Format ranked candidates for output
        ranked_output = []
        for i, item in enumerate(ranked[:5], 1):  # Top 5
            ranked_output.append({
                "rank": i,
                "asin": item["candidate"]["asin"],
                "title": item["candidate"]["title"],
                "metrics": {
                    "price": item["candidate"]["price"],
                    "rating": item["candidate"]["rating"],
                    "reviews": item["candidate"]["reviews"]
                },
                "score_breakdown": item["scores"]
            })

        # Select the top candidate
        winner = ranked[0] if ranked else None

        step.add_metadata("ranking_criteria", {
            "primary": "review_count (50% weight)",
            "secondary": "rating (30% weight)",
            "tertiary": "price_proximity (20% weight)"
        })
        step.add_metadata("ranked_candidates", ranked_output)

        if winner:
            step.set_output({
                "selected_competitor": {
                    "asin": winner["candidate"]["asin"],
                    "title": winner["candidate"]["title"],
                    "price": winner["candidate"]["price"],
                    "rating": winner["candidate"]["rating"],
                    "reviews": winner["candidate"]["reviews"]
                }
            })
            step.set_reasoning(
                f"Selected {winner['candidate']['title']} with highest overall score "
                f"({winner['scores']['total_score']:.2f}) - top review count ({winner['candidate']['reviews']:,}) "
                f"with strong rating ({winner['candidate']['rating']}★)"
            )

            return winner["candidate"]
        else:
            step.set_output({"selected_competitor": None})
            step.set_reasoning("No qualified competitors found")
            return None


def run_competitor_selection():
    """Run the complete competitor selection pipeline"""
    # Initialize tracer
    tracer = XRayTracer(
        name="Competitor Product Selection",
        storage_path="../traces"
    )

    tracer.add_metadata("reference_product", REFERENCE_PRODUCT)

    try:
        # Step 1: Generate keywords
        keywords = step_1_generate_keywords(tracer, REFERENCE_PRODUCT)

        # Step 2: Search for candidates
        candidates = step_2_search_candidates(tracer, keywords)

        # Step 3: Apply filters
        filtered_candidates = step_3_apply_filters(tracer, candidates, REFERENCE_PRODUCT)

        # Step 4: LLM relevance evaluation
        relevant_candidates = step_4_llm_relevance(tracer, filtered_candidates, REFERENCE_PRODUCT)

        # Step 5: Rank and select
        winner = step_5_rank_and_select(tracer, relevant_candidates, REFERENCE_PRODUCT)

        # Save the trace
        trace_id = tracer.save()

        print(f"✓ Pipeline completed successfully")
        print(f"✓ Trace ID: {trace_id}")
        print(f"✓ Selected competitor: {winner['title'] if winner else 'None'}")

        return trace_id

    except Exception as e:
        tracer.save()
        print(f"✗ Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    run_competitor_selection()
