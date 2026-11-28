"""Automated verification suite for TSUS Hyderabad A2UI 1.0 Backend."""

from __future__ import annotations

import asyncio

from agent import handle_turn
from tsus_data import IMAGES_DIR, OFFICIAL_IMAGES, kb


async def run_tests() -> None:
    kb.load_snapshot_if_present()
    assert len(kb.pages) >= 20, f"Expected >=20 indexed pages, got {len(kb.pages)}"

    missing = []
    for key, web_path in OFFICIAL_IMAGES.items():
        rel = web_path.replace("/images/", "")
        if not (IMAGES_DIR / rel).exists():
            missing.append((key, web_path))
    assert not missing, f"Missing local images: {missing}"
    print(f"[PASS] All {len(OFFICIAL_IMAGES)} referenced local images exist on disk.")

    test_cases = [
        ("welcome", None, "WelcomeOverviewGrid"),
        ("Good morning", None, "WelcomeOverviewGrid"),
        ("What is your WhatsApp number?", None, "DirectQuestionCard"),
        ("What are the school timings?", None, "DirectQuestionCard"),
        ("What is the age limit for LKG and Grade 1?", None, "DirectQuestionCard"),
        ("What is the teacher student ratio?", None, "DirectQuestionCard"),
        ("Which board is this school affiliated to?", None, "DirectQuestionCard"),
        ("Do you have a swimming pool or hostel?", None, "DirectQuestionCard"),
        ("Is lunch provided at school?", None, "DirectQuestionCard"),
        ("Tell me about TSUS and 1-4-20", None, "AboutTsusCard"),
        ("Show academics PK to Grade 12", None, "AcademicsStagesGrid"),
        ("Senior secondary streams Science Commerce Humanities", None, "SeniorSecondaryCard"),
        ("Tell me about Wonder Time and Shri Sparsh", None, "ShriDifferentiatorsCard"),
        ("Show campus facilities and Thinking Arcade", None, "CampusFacilitiesGallery"),
        ("Show leadership org chart", None, "LeadershipOrgChartCard"),
        ("Show knowledge graph", None, "KnowledgeGraphCard"),
        ("Show department links and org structure", None, "KnowledgeGraphCard"),
        ("Tell me about Dr. Jyothi Reddy", None, "DirectQuestionCard"),
        ("Career counselling and university placements", None, "CareerCounsellingCard"),
        ("CFORE ranking and awards", None, "AchievementsShowcaseCard"),
        ("AC bus transport and infirmary safety", None, "TransportSafetyCard"),
        ("School timings and uniform FAQs", None, "FaqDirectoryCard"),
        ("Book a school tour", None, "AdmissionsTourForm"),
        ("What are the fees?", None, "DirectQuestionCard"),
        ("Compare with Oakridge school", None, "OutOfScopeGuardrailCard"),
        ("Write a python script for fibonacci", None, "OutOfScopeGuardrailCard"),
    ]

    for msg, act, expected_macro in test_cases:
        res = await handle_turn(user_text=msg, action=act)
        assert res["a2ui_messages"], f"Empty A2UI messages for: {msg}"
        assert expected_macro in res["express_source"], (
            f"For '{msg}', expected {expected_macro} in express_source, got: {res['express_source'][:140]}"
        )
        assert "obsidian" not in res["reply_text"].lower(), f"Found banned word 'obsidian' in reply for: {msg}"
        print(f"[PASS] '{msg[:44]:44s}' -> {expected_macro}")

    confirm = await handle_turn(
        action={
            "name": "confirm_enquiry",
            "context": {
                "parentName": "Priya Sharma",
                "studentName": "Aarav Sharma",
                "grade": ["Grade 1 (6 yrs)"],
                "academicYear": ["2027–28"],
                "mobile": "+91 9876543210",
                "email": "priya@example.com",
            },
        }
    )
    assert "EnquiryConfirmationCard" in confirm["express_source"]
    assert "TSUS-" in confirm["reply_text"]
    print(f"[PASS] Admissions Enquiry Confirmation -> {confirm['reply_text']}")
    print("\nALL 27 BACKEND VERIFICATION TESTS PASSED!")


if __name__ == "__main__":
    asyncio.run(run_tests())
