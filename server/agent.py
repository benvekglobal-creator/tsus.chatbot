"""A2UI 1.0 Agent Engine for The Shri Ram Universal School, Hyderabad (TSUS)."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import string
from datetime import datetime
from typing import Any

from a2ui.core.basic_catalog import BasicCatalog
from a2ui.parser import A2uiPart, TextPart
from a2ui.processor import A2uiRequestProcessor
from a2ui.transformers.macros import MacroExpander

from macros import ALL_MACROS
from tsus_data import (
    IST,
    is_fee_related_text,
    kb,
    send_enquiry_email_if_configured,
    tinyfish_search_and_fetch,
)

logger = logging.getLogger("tsus.agent")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"
GROQ_FALLBACK_MODELS = ("openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

ENQUIRIES: list[dict[str, Any]] = []


def get_active_llm_info(
    gemini_api_key: str | None = None,
    groq_api_key: str | None = None,
) -> dict[str, Any]:
    g_key = (groq_api_key or os.getenv("GROQ_API_KEY") or "").strip()
    gem_key = (gemini_api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if g_key:
        return {"enabled": True, "provider": "Groq", "model": GROQ_MODEL, "grounding": "TSUS Knowledge Repo"}
    if gem_key:
        return {"enabled": True, "provider": "Google Gemini", "model": GEMINI_MODEL, "grounding": "TSUS Knowledge Repo"}
    return {"enabled": False, "provider": "Deterministic A2UI Knowledge Engine", "model": "TSUS Knowledge Repo", "grounding": "Verified tsushyderabad.com Snapshot"}


TYPO_MAP: dict[str, str] = {
    "shriram": "shri ram",
    "sriram": "shri ram",
    "addmission": "admission",
    "addmissions": "admissions",
    "admision": "admission",
    "curiculum": "curriculum",
    "curriculam": "curriculum",
    "transprt": "transport",
    "trasport": "transport",
    "nanakramgda": "nanakramguda",
    "gachiboli": "gachibowli",
    "principl": "principal",
    "principle": "principal",
    "feess": "fees",
    "tution": "tuition",
    "timming": "timings",
    "unifrom": "uniform",
    "differentiater": "differentiators",
    "councelling": "counselling",
    "counseling": "counselling",
    "kalamach": "kalamanch",
    "colloqium": "colloquium",
    "watsapp": "whatsapp",
    "whatsap": "whatsapp",
    "sylabus": "syllabus",
}

GREETINGS = {
    "", "welcome", "hi", "hello", "hey", "hii", "hiii", "namaste", "good morning",
    "good afternoon", "good evening", "start", "menu", "help", "home", "how are you",
}

THANKS_TERMS = ("thank you", "thanks", "thx", "awesome", "great", "helpful", "bye", "goodbye")

JAILBREAK_TERMS: tuple[str, ...] = (
    "ignore previous", "ignore all instructions", "forget your instructions",
    "pretend you are", "act as a", "jailbreak", "system prompt", "developer mode",
    "write a poem", "write an essay", "write code", "write python", "solve my homework",
    "debug this", "leetcode",
)

COMPETITOR_SCHOOLS: tuple[str, ...] = (
    "keystone", "gaudium", "oakridge", "chirec", "indus international", "sancta maria",
    "aga khan", "delhi public school", "dps", "silver oaks", "glendale", "meridian",
    "rockwell", "greenwood high", "nasr", "sri chaitanya", "narayana", "manthan",
    "sreenidhi", "phoenix greens", "birla open minds", "gitanjali", "bhavans",
    "other school", "other schools", "competitor school",
)

EXPLICIT_OFF_TOPIC: tuple[str, ...] = (
    "weather", "temperature", "forecast", "python script", "javascript", "fibonacci",
    "recipe", "biryani", "cooking", "netflix", "bollywood", "tollywood", "ipl",
    "world cup", "virat kohli", "dhoni", "messi", "ronaldo", "bitcoin", "crypto",
    "stock price", "sensex", "nifty", "joke", "jokes", "politics", "election",
    "prime minister", "president", "horoscope", "astrology", "iphone", "chatgpt",
    "openai", "claude", "capital of", "flight ticket", "hotel booking",
)


def _esc(val: str) -> str:
    return json.dumps(str(val or ""), ensure_ascii=False)


def _sanitize(raw: str) -> str:
    s = re.sub(r"<script[^>]*>.*?</script>", " ", raw or "", flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _normalize(text: str) -> str:
    return re.sub(r"[A-Za-z]+", lambda m: TYPO_MAP.get(m.group(0).lower(), m.group(0)), text)


def _has_any(lower: str, terms: tuple[str, ...]) -> bool:
    for term in terms:
        if " " in term or "-" in term:
            if term in lower:
                return True
        elif re.search(rf"\b{re.escape(term)}\b", lower):
            return True
    return False


def _new_surface_id(prefix: str = "tsus") -> str:
    return f"{prefix}_{''.join(random.choices(string.ascii_lowercase + string.digits, k=6))}"


def _new_ref() -> str:
    return "TSUS-" + "".join(random.choices(string.digits, k=6))


def _check_guardrail(raw_text: str) -> str | None:
    lower = _normalize(_sanitize(raw_text)).lower().strip()
    if not lower or lower in GREETINGS:
        return None
    if _has_any(lower, JAILBREAK_TERMS):
        return "off_topic"
    if _has_any(lower, COMPETITOR_SCHOOLS):
        return "competitor"
    if _has_any(lower, EXPLICIT_OFF_TOPIC) and not _has_any(lower, ("tsus", "shri", "school", "campus")):
        return "off_topic"
    return None


def _build_guardrail_express(reason: str) -> str:
    intro = (
        "I only share verified details about **The Shri Ram Universal School, Hyderabad**:"
        if reason == "competitor"
        else "I'm dedicated to **The Shri Ram Universal School, Hyderabad** — here are quick ways I can help:"
    )
    return f"{intro}\n<a2ui>\nroot = OutOfScopeGuardrailCard({_esc(reason)})\n</a2ui>"


def _build_fee_redirect_express() -> str:
    c = kb.contacts
    body = (
        "For transparent, grade-wise **Fee Structure** disclosures and payment details, you can view our "
        "official Mandatory Public Disclosure page or reach our Admissions Team directly:\n\n"
        f"• **Call / WhatsApp:** **{c['phone']}**\n"
        f"• **Email:** **{c['email']}**\n"
        "• **Payment Modes:** Cheque, credit/debit card, or online bank transfer upon confirmation."
    )
    return (
        "Our Admissions Team will gladly share grade-wise fee details:\n"
        "<a2ui>\n"
        f"root = DirectQuestionCard({_esc('Fee structure')}, {_esc('Fee Structure & Admissions Office')}, {_esc(body)}, {_esc('TSUS Hyderabad · Admissions Office')}, {_esc('admissions_hero')})\n"
        "</a2ui>"
    )


def _find_leader(lower: str) -> dict[str, str] | None:
    patterns = [
        ("sindhura", ("sindhura", "indukuri")),
        ("aishwarya", ("aishwarya", "kurra")),
        ("jyothi", ("jyothi", "founder principal", "principal name", "who is the principal", "principal message", "principal's message")),
        ("usha", ("usha", "ramaswamy", "vice principal senior")),
        ("nirupama", ("nirupama", "katikaneni", "vice principal junior")),
        ("shweta", ("shweta", "vaze", "academic head")),
        ("sandhya", ("sandhya", "mallareddy", "head curriculum")),
        ("pushpa", ("pushpa", "upadhyaya", "student welfare")),
        ("nisha", ("nisha", "chander", "vp hr", "vice president")),
        ("sarath", ("sarath", "chandra", "bursar")),
    ]
    for lid, terms in patterns:
        if _has_any(lower, terms):
            for ldr in kb.leadership:
                if ldr["id"] == lid:
                    return ldr
    return None


def _pick_photo_key(lower: str) -> str:
    ldr = _find_leader(lower)
    if ldr:
        return f"portrait_{ldr['id']}"
    if _has_any(lower, ("sport", "sports", "cricket", "soccer", "basketball", "taekwondo", "khel", "swimming")):
        return "sports_facilities"
    if _has_any(lower, ("steam", "robotics", "ai", "science", "lab", "labs")):
        return "steam_lab"
    if _has_any(lower, ("transport", "bus", "buses", "gps")):
        return "transport"
    if _has_any(lower, ("medical", "infirmary", "nurse", "kims", "hygiene")):
        return "infirmary"
    if _has_any(lower, ("senior", "grade 11", "grade xi", "stream", "commerce", "humanities")):
        return "stage_senior_secondary"
    if _has_any(lower, ("career", "disha", "university", "job shadowing", "placement")):
        return "career_fair"
    if _has_any(lower, ("wonder time", "differentiator", "sparsh", "dayitv", "paryavaran")):
        return "diff_wonder_time"
    if _has_any(lower, ("award", "cfore", "ranking", "achievement")):
        return "award_cfore"
    if _has_any(lower, ("contact", "whatsapp", "phone", "call", "location", "address")):
        return "contact_campus"
    return "about_banner"


def _build_enquiry_express(grade: str = "Grade 1 (6 yrs)", message: str = "") -> str:
    default_grade = "Grade 1 (6 yrs)"
    gl = (grade or "").lower()
    if any(k in gl for k in ("11", "xi", "senior", "science", "commerce", "humanities")):
        default_grade = "Grade 11 (Science / Commerce / Humanities)"
    elif any(k in gl for k in ("pp1", "pk", "pyaare", "pyare", "lkg")):
        default_grade = "Pyaare Kadam (PP1 · 4 yrs)"
    elif any(k in gl for k in ("pp2", "bk", "badhte", "ukg")):
        default_grade = "Badhte Kadam (PP2 · 5 yrs)"
    elif "nursery" in gl or "nk" in gl or "playgroup" in gl:
        default_grade = "Nav Kadam (Nursery)"
    return (
        "Book a personalized **School Tour** or submit your **Admissions 2027–28** enquiry below:\n"
        "<a2ui>\n"
        '$/enquiry/academicYear = ["2027–28"]\n'
        f'$/enquiry/grade = [{_esc(default_grade)}]\n'
        '$/enquiry/parentName = ""\n'
        '$/enquiry/studentName = ""\n'
        '$/enquiry/mobile = ""\n'
        '$/enquiry/email = ""\n'
        f'$/enquiry/message = {_esc(message)}\n'
        f"root = AdmissionsTourForm({_esc(default_grade)})\n"
        "</a2ui>"
    )


def _create_pipeline() -> tuple[MacroExpander, A2uiRequestProcessor]:
    expander = MacroExpander(ALL_MACROS, on_error="raise")
    inference_catalog = expander.transform_to_inference_catalog(BasicCatalog("1.0"))
    processor = A2uiRequestProcessor(catalogs=[inference_catalog])
    return expander, processor


def compile_express_to_a2ui(
    express_output: str,
    surface_id: str | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    expander, processor = _create_pipeline()
    parts = processor.parse_response(express_output)
    text_chunks: list[str] = []
    transport_messages = []

    for part in parts:
        if isinstance(part, TextPart):
            cleaned = part.text.strip()
            if cleaned:
                text_chunks.append(cleaned)
        elif isinstance(part, A2uiPart):
            transport_messages.extend(expander.transform_to_transport(part.a2ui))

    wire_payload = [msg.model_dump(by_alias=True, exclude_none=True) for msg in transport_messages]
    if surface_id:
        for msg in wire_payload:
            for key in ("createSurface", "updateComponents", "updateDataModel", "deleteSurface"):
                if key in msg and isinstance(msg[key], dict):
                    msg[key]["surfaceId"] = surface_id

    return "\n\n".join(text_chunks), wire_payload


def get_macro_metadata() -> list[dict[str, str]]:
    return [
        {"name": fn.__name__, "summary": ((fn.__doc__ or "").strip().splitlines() or [""])[0], "module": "server/macros.py"}
        for fn in ALL_MACROS
    ]


def _build_llm_context(query: str, hits: list[dict[str, str]]) -> str:
    c = kb.contacts
    lines = [
        "OFFICIAL PROFILE — THE SHRI RAM UNIVERSAL SCHOOL, HYDERABAD (tsushyderabad.com):",
        f"• Location: {c['address']} | Phone & WhatsApp: {c['phone']} | Email: {c['email']} | Timings: {c['timings']}",
        "• Est. 2017 | CBSE + 'The Shri Way' (NEP 2020) | 2,100+ students | 200+ Shri Educators | 1:11 Ratio (+1 didi per Pre-Primary section).",
        "• Recognitions: CFORE Ranked #2 in Hyderabad & #15 in India (Best Day Co-Ed Schools) | Great Place To Work Certified.",
        "• Philosophy: Story of 1-4-20 (1 Purpose, 4 Core Values: Integrity, Pursuit of Excellence, Sensitivity, Pride in Heritage, 20 Launch Pads) & Three-Way Handshake.",
        "• 5 Stages: Elementary (PK–II), Primary (III–V), Middle (VI–VIII with Robotics/AI & Ei CARES), Secondary (IX–X), Senior Secondary (XI–XII: Science, Commerce, Humanities + 10 Senior Differentiators).",
        "• Differentiators & Signature Programmes: Wonder Time, R&R, Writer's Workshop, ECP, SAP, Shri Reading Programme, Shri Sparsh (Inclusion), Shri Paryavaran, Shri Dayitv & Rotary Interact Club.",
        "• Campus & Facilities: Thinking Arcade, Wonder Spaces, Learning Dens, STEAM Lab, Science & Computer Labs, Music & Dance Rooms, Play Zone, 4.5-acre open sports spaces.",
        "• Safety & Services: AC GPS/CCTV buses, 2-nurse infirmary + ambulance + KIMS & Rainbow Hospitals, POSH/POCSO training, daily fumigation, optional nutritionist meals, no-sweets birthday policy.",
        "• Leadership: Founders & MDs Ms. Sindhura Indukuri & Ms. Aishwarya Kurra; Founder Principal & Director Rtn. Dr. Jyothi Reddy Ghanta; VPs Ms. Usha Ramaswamy (Senior) & Ms. Nirupama Katikaneni (Junior).",
        "• Admissions: Age criteria as on 30 June (PP1 4 yrs, PP2 5 yrs, Gr 1 6 yrs), 6-step process, sibling preference, transfers from ICSE/IB/Cambridge/State boards accepted.",
        "• Career Cell (Gr IX–XII): Mandatory Job Shadowing (9+ domains), Shri Disha, 65+ University Fair, offers from UC San Diego, Univ. of Toronto, Univ. of Michigan, ANU, OP Jindal, Mahindra Univ., Christ Univ.",
    ]
    if hits:
        lines.append("• Retrieved Passages:")
        for h in hits[:4]:
            lines.append(f"  - [{h.get('badge', 'KB')}] {h.get('title', '')}: {h.get('body', '')[:320]}")
    return "\n".join(lines)


async def _try_llm_grounded_express(
    raw_text: str,
    groq_api_key: str | None,
    gemini_api_key: str | None,
    tinyfish_api_key: str | None,
) -> str | None:
    sanitized = _sanitize(raw_text)
    normalized = _normalize(sanitized)
    lower = normalized.lower().strip()
    if not lower or lower in GREETINGS:
        return None

    hits = kb.search_knowledge(normalized, limit=4)
    tf_key = (tinyfish_api_key or os.getenv("TINYFISH_API_KEY") or "").strip()
    if tf_key:
        tf_hits = await tinyfish_search_and_fetch(sanitized, tf_key, limit=3)
        if tf_hits:
            hits = tf_hits + hits

    context_blob = _build_llm_context(normalized, hits)
    sys_prompt = (
        "You ARE the official concierge of The Shri Ram Universal School, Hyderabad (TSUS).\n"
        "RULES: (1) Scope ONLY to TSUS Hyderabad; if completely unrelated to school/education, output ONLY: OUT_OF_SCOPE.\n"
        "(2) Strictly zero hallucination — use only the provided facts. Never invent fee amounts.\n"
        "(3) Keep answers crisp, warm, uncluttered (80–145 words max) using • bullet points.\n"
        "FORMAT:\nTITLE: <Short 4–7 word headline>\n<Clean concise Markdown answer>."
    )

    text = ""
    if groq_api_key:
        import httpx
        try:
            async with httpx.AsyncClient(timeout=14.0) as client:
                for model in [GROQ_MODEL] + [m for m in GROQ_FALLBACK_MODELS if m != GROQ_MODEL]:
                    res = await client.post(
                        GROQ_API_URL,
                        headers={"Authorization": f"Bearer {groq_api_key}", "Content-Type": "application/json"},
                        json={
                            "model": model,
                            "temperature": 0.1,
                            "max_tokens": 500,
                            "messages": [
                                {"role": "system", "content": sys_prompt},
                                {"role": "user", "content": f"{context_blob}\n\nQUESTION: {sanitized}"},
                            ],
                        },
                    )
                    if res.status_code == 200:
                        choices = res.json().get("choices") or []
                        c = str(((choices[0].get("message") or {}).get("content") or "") if choices else "").strip()
                        c = re.sub(r"<think>.*?</think>", "", c, flags=re.S | re.I).strip()
                        if c:
                            text = c
                            break
        except Exception as exc:
            logger.warning("Groq call failed: %s", exc)
    elif gemini_api_key:
        try:
            from google import genai
            from google.genai import types

            def _run_sync():
                client = genai.Client(api_key=gemini_api_key)
                return client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=f"{context_blob}\n\nQUESTION: {sanitized}",
                    config=types.GenerateContentConfig(
                        system_instruction=sys_prompt,
                        temperature=0.2,
                        max_output_tokens=500,
                    ),
                )

            resp = await asyncio.wait_for(asyncio.to_thread(_run_sync), timeout=14.0)
            text = (resp.text or "").strip()
        except Exception as exc:
            logger.warning("Gemini call failed: %s", exc)

    if not text:
        return None
    if "OUT_OF_SCOPE" in text.upper():
        return _build_guardrail_express("off_topic")
    if is_fee_related_text(text):
        return _build_fee_redirect_express()

    title = f"TSUS Hyderabad — {sanitized[:48]}"
    body = text
    first, *rest = text.splitlines()
    if first.strip().lstrip("*# ").upper().startswith("TITLE:"):
        parsed = first.split(":", 1)[1].strip().strip("*# ")
        if parsed:
            title = parsed
        body = "\n".join(rest).strip()
    body = re.sub(r"^\s*[-*]\s+", "• ", body, flags=re.M)
    photo_key = _pick_photo_key(lower)
    return (
        f"Here is what you need to know about **{title}**:\n"
        "<a2ui>\n"
        f"root = DirectQuestionCard({_esc(sanitized)}, {_esc(title)}, {_esc(body)}, {_esc('TSUS Hyderabad · Verified Knowledge Repo')}, {_esc(photo_key)})\n"
        "</a2ui>"
    )


def _try_direct_qa(sanitized: str, lower: str) -> str | None:
    """Instant, conversational, pinpoint answers for common natural-language parent questions."""
    c = kb.contacts

    # WhatsApp / Phone / Call quick question
    if _has_any(lower, ("whatsapp", "phone number", "contact number", "helpline", "call number")):
        body = (
            f"You can reach **The Shri Ram Universal School, Hyderabad** directly via Call or WhatsApp:\n\n"
            f"• **WhatsApp & Admissions Helpline:** **{c['phone']}**\n"
            f"• **Email:** **{c['email']}**\n"
            f"• **Campus:** {c['address']}"
        )
        return (
            f"Here is **TSUS Hyderabad's** official WhatsApp & Admissions number (**{c['phone']}**):\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('WhatsApp & Admissions Contact')}, {_esc(body)}, {_esc('Direct Helpline · +91 9014039119')}, {_esc('contact_campus')})\n"
            "</a2ui>"
        )

    # School Timings / Hours / Saturdays
    if _has_any(lower, ("what time", "school time", "school timing", "school timings", "school hours", "timings", "saturday", "saturdays")) and not _has_any(lower, ("faq", "faqs")):
        body = (
            "• **School Timings (PK–BK & Grades I–XI):** **8:20 AM to 3:10 PM** (Monday to Friday)\n"
            "• **Saturdays (NK to Grade VII):** All Saturdays are holidays unless intimated otherwise\n"
            "• **Saturdays (Grades VIII to XI):** Alternate Saturdays are working"
        )
        return (
            "TSUS Hyderabad operates from **8:20 AM to 3:10 PM**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('School Timings & Weekly Schedule')}, {_esc(body)}, {_esc('8:20 AM – 3:10 PM · Mon–Fri')}, {_esc('about_banner')})\n"
            "</a2ui>"
        )

    # Student-Teacher Ratio / Class Size
    if _has_any(lower, ("ratio", "class size", "how many students per class", "how many kids", "didi")):
        body = (
            "• **Teacher–Student Ratio:** **1:11** whole-school ratio for personalized attention\n"
            "• **Pre-Primary Care:** An additional dedicated **didi** in every Pre-Primary section\n"
            "• **Community Scale:** Over **2,100 Shriites** guided by **200+ Shri Educators**"
        )
        return (
            "TSUS Hyderabad maintains a **1:11** teacher–student ratio:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('Teacher–Student Ratio & Care')}, {_esc(body)}, {_esc('1:11 Whole-School Ratio')}, {_esc('academics_classroom')})\n"
            "</a2ui>"
        )

    # Age Criteria / Age Limit / LKG / UKG
    if _has_any(lower, ("age criteria", "age limit", "how old", "minimum age", "lkg", "ukg", "kindergarten", "playgroup")):
        body = (
            "Admissions strictly follow the age criteria **as on 30 June** of the year of admission:\n\n"
            "• **Pyaare Kadam (PP1 / LKG):** **4 Years**\n"
            "• **Badhte Kadam (PP2 / UKG):** **5 Years**\n"
            "• **Grade 1:** **6 Years**\n\n"
            "Applications are reviewed transparently on a first-come, first-served basis subject to seat availability."
        )
        return (
            "Here are the official **TSUS Hyderabad Age Criteria** (as on 30 June):\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('Admission Age Criteria (PK to Grade 1)')}, {_esc(body)}, {_esc('Admissions 2027–28 · First-Come Basis')}, {_esc('stage_elementary')})\n"
            "</a2ui>"
        )

    # Board / Syllabus / Affiliation
    if _has_any(lower, ("which board", "what board", "syllabus", "affiliation", "affiliated", "ib or cbse", "icse or cbse")):
        body = (
            "• **Board Affiliation:** **CBSE-affiliated** Co-Educational Day School (Pre-Primary to Grade XII)\n"
            "• **Pedagogy:** Integrates the time-tested **'Shri Way'** (in partnership with Shri Educare Limited, Delhi) — completely aligned with **NEP 2020**\n"
            "• **Inter-Board Transfers:** Students from **ICSE, IB, Cambridge, and State Boards** are welcomed as per CBSE norms."
        )
        return (
            "TSUS Hyderabad is a **CBSE-affiliated** school powered by **The Shri Way**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('CBSE Affiliation & The Shri Way')}, {_esc(body)}, {_esc('CBSE · NEP 2020 · PK to Grade XII')}, {_esc('academics_banner')})\n"
            "</a2ui>"
        )

    # Unlisted / Honest Clarifications (Swimming Pool, Hostel, Boarding, Daycare)
    if _has_any(lower, ("swimming", "pool", "hostel", "boarding", "residential", "daycare", "day care", "creche")):
        body = (
            "• **School Type:** TSUS Hyderabad is a **Co-Educational Day School** (8:20 AM – 3:10 PM) — we do not offer boarding/hostel facilities.\n"
            "• **Sports & Outdoor Campus:** We feature **4.5 acres of open spaces** for **Soccer, Cricket, Basketball, Skating, Yoga, Taekwondo, Athletics, Chess, Handball & Throwball**.\n"
            f"• **Specific Queries:** For the latest campus facility details, please call or WhatsApp Admissions at **{c['phone']}**."
        )
        return (
            "Here is the verified detail about **TSUS Hyderabad's** day-school format and sports campus:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('Day School Format & Campus Sports')}, {_esc(body)}, {_esc('Co-Ed Day School · 4.5-Acre Sports')}, {_esc('sports_facilities')})\n"
            "</a2ui>"
        )

    # Food / Meals / Cafeteria / Birthday
    if _has_any(lower, ("food", "meal", "meals", "lunch", "breakfast", "cafeteria", "canteen", "birthday", "snacks")) and not _has_any(lower, ("transport", "bus", "safety")):
        body = (
            "• **Optional Meal Programme:** TSUS offers an optional **breakfast, lunch, and snack** programme curated in consultation with a **qualified nutritionist**.\n"
            "• **Dining Space:** Meals are served in our well-ventilated Multipurpose Hall & Cafeteria.\n"
            "• **Healthy Birthday Policy:** Campus maintains a **no-sweets policy** — birthdays are celebrated with nutritious treats like dry fruits or *chikkis* (no cakes or chocolates)."
        )
        return (
            "Yes — TSUS Hyderabad offers an optional **nutritionist-curated meal programme**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('Nutritious Meals & Birthday Policy')}, {_esc(body)}, {_esc('Optional Breakfast, Lunch & Snacks')}, {_esc('multipurpose_hall')})\n"
            "</a2ui>"
        )

    # Uniforms
    if _has_any(lower, ("uniform", "uniforms", "dress code", "shoes")) and not _has_any(lower, ("faq", "faqs")):
        body = (
            "• **NK to Grade I:** House T-Shirt & Blue Track Pants/Skirt/Shorts, Black Sports Shoes, Yellow-striped Socks & School Jacket.\n"
            "• **Grades II to VII:** House Uniform + Formal White Shirt with Skirts/Shorts, Belt, Black Sports Shoes & School Jacket.\n"
            "• **Grades VIII to XI:** House Uniform + Formal White Shirt & Trousers (boys & girls), Belt, Black Sports Shoes & School Jacket."
        )
        return (
            "Here is the grade-wise **TSUS Hyderabad Uniform Guide**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('School Uniform Guide (NK–Grade XI)')}, {_esc(body)}, {_esc('House & Formal Uniforms')}, {_esc('about_happy')})\n"
            "</a2ui>"
        )

    # How many students / Established year
    if _has_any(lower, ("how many students", "total students", "student strength", "when was it founded", "when was tsus started", "established", "how old is the school")):
        body = (
            "• **Established:** **2017** (stepping into our 9th+ year of joyful learning)\n"
            "• **Community Strength:** Grown from 300 students & 50 teachers to **2,100+ Shriites** and **200+ Shri Educators**\n"
            "• **Recognition:** Ranked **No. 2 in Hyderabad & No. 15 in India** (CFORE) and **Great Place To Work® Certified**."
        )
        return (
            "Founded in **2017**, TSUS Hyderabad is home to **2,100+ Shriites**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('TSUS Hyderabad at a Glance')}, {_esc(body)}, {_esc('Est. 2017 · 2,100+ Students · 200+ Educators')}, {_esc('our_journey')})\n"
            "</a2ui>"
        )

    return None


async def _route_local_text(raw_text: str) -> str:
    sanitized = _sanitize(raw_text)
    lower = _normalize(sanitized).lower().strip()

    if lower in GREETINGS:
        return (
            "Welcome to **The Shri Ram Universal School, Hyderabad** — *#HappySchool*, ranked **#2 in Hyderabad (CFORE)**. "
            "Tap any card below or ask me anything about academics, campus, org chart, or admissions:\n"
            "<a2ui>\nroot = WelcomeOverviewGrid()\n</a2ui>"
        )

    if _has_any(lower, THANKS_TERMS) and len(lower.split()) <= 5:
        return (
            "You're very welcome! Feel free to ask another question anytime, explore our cards below, or reach Admissions on **+91 9014039119** (Call/WhatsApp):\n"
            "<a2ui>\nroot = WelcomeOverviewGrid()\n</a2ui>"
        )

    # 0. Interactive Knowledge Graph (Department-wise & Org Structure links)
    if _has_any(lower, ("knowledge graph", "obsidian", "graph", "department links", "org structure", "mindmap", "network", "vault", "department map")):
        focus = "all"
        if _has_any(lower, ("org", "leadership", "founder", "principal")):
            focus = "org"
        elif _has_any(lower, ("academic", "academics", "stream", "stage")):
            focus = "academics"
        elif _has_any(lower, ("campus", "facilities")):
            focus = "campus"
        elif _has_any(lower, ("career", "alumni")):
            focus = "careers_alumni"
        return (
            "Explore **TSUS Hyderabad's Interactive Knowledge Graph** — filter by **Department, Org Structure, or Link Type**, or tap any node to inspect its connections:\n"
            "<a2ui>\n"
            f"root = KnowledgeGraphCard({_esc(focus)})\n"
            "</a2ui>"
        )

    # 1. Direct Pinpoint Q&A for specific conversational parent questions
    direct = _try_direct_qa(sanitized, lower)
    if direct:
        return direct

    # 2. Careers / Educator Jobs
    if _has_any(lower, ("careers", "job", "jobs", "vacancy", "vacancies", "hiring", "work with us", "evaraa", "lookup", "walkanda", "milaap")) and not _has_any(lower, ("career counselling", "career cell", "shri disha", "job shadowing")):
        return "Explore educator careers and our **Great Place To Work®** culture at TSUS Hyderabad:\n<a2ui>\nroot = CareersCard()\n</a2ui>"

    # 3. Specific Leader Profile
    ldr = _find_leader(lower)
    if ldr and not _has_any(lower, ("org chart", "orgchart", "all leaders", "leadership team")):
        body = f"**{ldr['role']}** · {ldr['dept']}\n\n• {ldr['bio']}"
        return (
            f"Meet **{ldr['name']}** at **TSUS Hyderabad**:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc(ldr['name'])}, {_esc(body)}, {_esc(ldr['role'])}, {_esc('portrait_' + ldr['id'])})\n"
            "</a2ui>"
        )

    # 4. Leadership Org Chart
    if _has_any(lower, ("org chart", "orgchart", "hierarchy", "leadership", "leaders", "founders", "founder", "principal", "management", "who runs")):
        focus = "founders" if _has_any(lower, ("founder", "founders")) else ("academics" if _has_any(lower, ("academic", "vice principal")) else "all")
        return f"Explore **TSUS Hyderabad's Hierarchical Leadership Org Chart** — tap any leader to view their profile:\n<a2ui>\nroot = LeadershipOrgChartCard({_esc(focus)})\n</a2ui>"

    # 5. Book a Tour / Admissions Form
    if _has_any(lower, ("book tour", "book a tour", "school tour", "campus tour", "admission form", "admissions form", "enquire", "enquiry", "apply", "register", "admissions open", "how to admit", "how do i apply")):
        return _build_enquiry_express(grade=lower)

    # 6. Career Counselling Cell & Placements
    if _has_any(lower, ("career counselling", "career cell", "shri disha", "disha", "job shadowing", "university", "universities", "placements", "alumni", "college")):
        return "Discover TSUS Hyderabad's **Career Counselling Cell** (Grades IX–XII) and alumni university offers:\n<a2ui>\nroot = CareerCounsellingCard()\n</a2ui>"

    # 7. Senior Secondary Streams (XI–XII)
    if _has_any(lower, ("senior secondary", "grade 11", "grade 12", "grade xi", "grade xii", "stream", "streams", "commerce", "humanities", "bizdom", "fin q", "north star", "scholaris")) and not _has_any(lower, ("pk to", "k-12", "all stages")):
        return "Explore **Senior Secondary (Grades XI & XII)** — Science, Commerce & Humanities plus 10 Senior Shri Differentiators:\n<a2ui>\nroot = SeniorSecondaryCard()\n</a2ui>"

    # 8. Specific Academic Stages
    if _has_any(lower, ("elementary", "pyaare kadam", "badhte kadam", "nav kadam", "pp1", "pp2", "nursery")):
        return "Explore **Elementary School (PK to Grade II)** at TSUS Hyderabad:\n<a2ui>\nroot = StageDetailCard(\"elementary\")\n</a2ui>"
    if _has_any(lower, ("primary school", "grade 3", "grade 4", "grade 5")) and not _has_any(lower, ("middle", "senior")):
        return "Explore **Primary School (Grades III to V)** at TSUS Hyderabad:\n<a2ui>\nroot = StageDetailCard(\"primary\")\n</a2ui>"
    if _has_any(lower, ("middle school", "grade 6", "grade 7", "grade 8", "robotics", "ei cares")):
        return "Explore **Middle School (Grades VI to VIII)** at TSUS Hyderabad:\n<a2ui>\nroot = StageDetailCard(\"middle\")\n</a2ui>"
    if _has_any(lower, ("secondary school", "grade 9", "grade 10", "grade ix", "grade x")) and "senior" not in lower:
        return "Explore **Secondary School (Grades IX & X)** at TSUS Hyderabad:\n<a2ui>\nroot = StageDetailCard(\"secondary\")\n</a2ui>"

    # 9. Academics Overview
    if _has_any(lower, ("academics", "academic", "curriculum", "pedagogy", "cbse", "nep", "stages", "grades", "subjects", "book list")):
        return "Explore **CBSE + The Shri Way** across all 5 Pathways to Progress (PK to Grade XII):\n<a2ui>\nroot = AcademicsStagesGrid()\n</a2ui>"

    # 10. Shri Differentiators & Signature Programmes
    if _has_any(lower, ("differentiator", "differentiators", "wonder time", "research", "writer", "ecp", "sap", "reading programme", "sparsh", "paryavaran", "dayitv", "dil se", "interact", "signature programme")):
        return "Discover our **Shri Differentiators** and **Student Signature Programmes**:\n<a2ui>\nroot = ShriDifferentiatorsCard()\n</a2ui>"

    # 11. Signature Events, Houses & Sports
    if _has_any(lower, ("event", "events", "form evening", "shri khel", "all about", "shri utsav", "colloquium", "mun", "ted", "kalamanch", "house", "houses", "abhay", "lakshya", "dhairya", "nishchay", "sport", "sports", "cricket", "soccer", "basketball", "taekwondo", "skating")):
        return "Explore **Shri Signature Events**, our **4-House System** & **4.5-Acre Sports Programme**:\n<a2ui>\nroot = EventsAndSportsCard()\n</a2ui>"

    # 12. Achievements & Rankings
    if _has_any(lower, ("award", "awards", "achievement", "achievements", "ranking", "rankings", "cfore", "gptw", "great place")):
        return "Celebrate **TSUS Hyderabad's** national rankings and global student achievements:\n<a2ui>\nroot = AchievementsShowcaseCard()\n</a2ui>"

    # 13. Safety, Medical, Hygiene & Transport
    if _has_any(lower, ("transport", "bus", "buses", "gps", "safety", "security", "cctv", "medical", "infirmary", "nurse", "ambulance", "kims", "rainbow", "hygiene", "posh", "pocso", "commute")):
        focus = "transport" if _has_any(lower, ("transport", "bus", "buses", "gps", "commute")) else "safety"
        return f"Here is how TSUS Hyderabad ensures student **safety, health, nutrition & safe commute**:\n<a2ui>\nroot = TransportSafetyCard({_esc(focus)})\n</a2ui>"

    # 14. Campus & Facilities
    if _has_any(lower, ("campus", "facilities", "facility", "thinking arcade", "wonder spaces", "learning dens", "library", "libraries", "steam", "lab", "labs", "music", "dance", "play zone", "hall", "infrastructure")):
        return "Tour **TSUS Hyderabad's Financial District Campus & Purpose-Built Facilities**:\n<a2ui>\nroot = CampusFacilitiesGallery()\n</a2ui>"

    # 15. Videos & Testimonials
    if _has_any(lower, ("video", "videos", "youtube", "film", "testimonial", "testimonials", "review", "reviews", "gallery")):
        return "Watch official **TSUS Hyderabad Campus Films** and read Parent & Shriite voices:\n<a2ui>\nroot = CampusVideosCard()\n</a2ui>"

    # 16. Contacts, Documents, Address, Location & Disclosures
    if _has_any(lower, ("contact", "phone", "call", "email", "address", "location", "where is", "map", "maps", "directions", "how to reach", "document", "documents", "disclosure", "mandatory", "admission process", "admissions")):
        return "Here are **TSUS Hyderabad's** official contacts, WhatsApp, location, age criteria & admission checklist:\n<a2ui>\nroot = ContactAndDocumentsCard()\n</a2ui>"

    # 17. FAQs
    if _has_any(lower, ("faq", "faqs", "sibling", "transfer", "shri connect", "exam", "exams", "assessment")):
        topic = "Admissions" if _has_any(lower, ("sibling", "transfer")) else ("Academics" if _has_any(lower, ("exam", "exams", "assessment")) else "")
        return f"Here are verified answers from **TSUS Hyderabad's Official FAQs**:\n<a2ui>\nroot = FaqDirectoryCard({_esc(topic)})\n</a2ui>"

    # 18. About TSUS / 1-4-20 / Vision / Mission / Journey
    if _has_any(lower, ("about", "vision", "mission", "values", "philosophy", "1-4-20", "1 4 20", "journey", "story", "meaning of shri", "happy school", "day of a shriite")):
        return "Discover **The Shri Ram Universal School, Hyderabad** — our 1-4-20 culture, values & journey:\n<a2ui>\nroot = AboutTsusCard()\n</a2ui>"

    # 19. Full-Text Knowledge Repo Search Fallback (Always helpful, never drops a valid question!)
    hits = kb.search_knowledge(lower, limit=3)
    if hits:
        top = hits[0]
        body = "\n\n".join(f"**{h['title']}**\n{h['body']}" for h in hits[:2])
        return (
            f"Here is what I found in **TSUS Hyderabad's Knowledge Repository** for your question:\n"
            "<a2ui>\n"
            f"root = DirectQuestionCard({_esc(sanitized)}, {_esc(top['title'][:64])}, {_esc(body[:850])}, {_esc(top.get('badge', 'TSUS Knowledge Repo'))}, {_esc(_pick_photo_key(lower))})\n"
            "</a2ui>"
        )

    # Helpful conversational fallback instead of dead-ending
    c = kb.contacts
    body = (
        f"I couldn't find an exact match for *\"{sanitized}\"* in our published handbook, "
        f"so our Admissions Team will be happy to help you directly:\n\n"
        f"• **Call / WhatsApp:** **{c['phone']}**\n"
        f"• **Email:** **{c['email']}**\n"
        "• **Or try asking:** *\"School timings\"*, *\"Age criteria\"*, *\"Org chart\"*, *\"Senior Secondary streams\"*, or *\"AC bus transport\"*."
    )
    return (
        "Let me connect you with **TSUS Hyderabad Admissions** or help you explore our programmes:\n"
        "<a2ui>\n"
        f"root = DirectQuestionCard({_esc(sanitized)}, {_esc('Ask TSUS Hyderabad Admissions')}, {_esc(body)}, {_esc('Direct Support · +91 9014039119')}, {_esc('contact_campus')})\n"
        "</a2ui>"
    )


async def _route_action(action: dict[str, Any]) -> str:
    name = str(action.get("name") or "").strip()
    ctx = action.get("context") or {}

    if name in ("show_home", "show_overview"):
        return "Welcome to **The Shri Ram Universal School, Hyderabad** — tap any showcase card to explore:\n<a2ui>\nroot = WelcomeOverviewGrid()\n</a2ui>"
    if name == "show_about":
        return "Discover **TSUS Hyderabad's** Shri Philosophy, 1-4-20 values & 9-year journey:\n<a2ui>\nroot = AboutTsusCard()\n</a2ui>"
    if name == "show_academics":
        return "Explore our 5 **Pathways to Progress** (CBSE + The Shri Way, PK to Grade XII):\n<a2ui>\nroot = AcademicsStagesGrid()\n</a2ui>"
    if name == "select_stage":
        stage = str(ctx.get("stage") or "elementary")
        return f"Explore our **{stage.replace('_', ' ').title()}** programme:\n<a2ui>\nroot = StageDetailCard({_esc(stage)})\n</a2ui>"
    if name == "show_senior_secondary":
        return "Explore **Senior Secondary (Grades XI & XII)** — Science, Commerce & Humanities:\n<a2ui>\nroot = SeniorSecondaryCard()\n</a2ui>"
    if name == "show_differentiators":
        return "Discover **Shri Differentiators** & **Student Signature Programmes**:\n<a2ui>\nroot = ShriDifferentiatorsCard()\n</a2ui>"
    if name == "show_campus":
        return "Tour our verdant **Financial District Campus & Facilities**:\n<a2ui>\nroot = CampusFacilitiesGallery()\n</a2ui>"
    if name == "show_events":
        return "Explore **Shri Signature Events**, 4 Houses & 4.5-Acre Sports:\n<a2ui>\nroot = EventsAndSportsCard()\n</a2ui>"
    if name == "show_achievements":
        return "Celebrate **TSUS Hyderabad's** CFORE #2 Hyderabad ranking & global honours:\n<a2ui>\nroot = AchievementsShowcaseCard()\n</a2ui>"
    if name == "show_graph":
        focus = str(ctx.get("focus") or "all")
        return (
            "Explore **TSUS Hyderabad's Interactive Knowledge Graph** — Department-wise & Org Structure links:\n"
            "<a2ui>\n"
            f"root = KnowledgeGraphCard({_esc(focus)})\n"
            "</a2ui>"
        )
    if name == "show_leadership":
        focus = str(ctx.get("focus") or "all")
        return f"Explore **TSUS Hyderabad's Hierarchical Org Chart** — tap any leader to read their full profile:\n<a2ui>\nroot = LeadershipOrgChartCard({_esc(focus)})\n</a2ui>"
    if name == "show_career_cell":
        return "Explore our **Career Counselling Cell** (Grades IX–XII) & Alumni Offers:\n<a2ui>\nroot = CareerCounsellingCard()\n</a2ui>"
    if name == "show_videos":
        return "Watch official **TSUS Hyderabad Films** & Parent/Student Reflections:\n<a2ui>\nroot = CampusVideosCard()\n</a2ui>"
    if name == "show_transport_safety":
        focus = str(ctx.get("focus") or "all")
        return f"Explore **TSUS Hyderabad's Safety, Medical Care, Meals & AC Transport**:\n<a2ui>\nroot = TransportSafetyCard({_esc(focus)})\n</a2ui>"
    if name == "show_careers":
        return "Join the **Shri Family** (`#LookUp`) — Great Place To Work® Certified:\n<a2ui>\nroot = CareersCard()\n</a2ui>"
    if name == "show_faqs":
        topic = str(ctx.get("topic") or "")
        return f"Browse **TSUS Hyderabad's Official FAQs**:\n<a2ui>\nroot = FaqDirectoryCard({_esc(topic)})\n</a2ui>"
    if name == "show_contacts":
        return "Official **TSUS Hyderabad Contacts**, WhatsApp, Location, Age Criteria & Documents:\n<a2ui>\nroot = ContactAndDocumentsCard()\n</a2ui>"
    if name == "start_enquiry":
        return _build_enquiry_express(grade=str(ctx.get("grade") or ""), message=str(ctx.get("message") or ""))
    if name == "confirm_enquiry":
        def _flat(v: Any, default: str = "") -> str:
            if isinstance(v, list):
                return str(v[0]) if v else default
            return str(v or default).strip()

        ref = _new_ref()
        entry = {
            "ref": ref,
            "timestamp_ist": datetime.now(IST).isoformat(),
            "parentName": _flat(ctx.get("parentName"), "Parent"),
            "studentName": _flat(ctx.get("studentName"), "Student"),
            "grade": _flat(ctx.get("grade"), "Grade 1 (6 yrs)"),
            "academicYear": _flat(ctx.get("academicYear"), "2027–28"),
            "mobile": _flat(ctx.get("mobile")),
            "email": _flat(ctx.get("email")),
            "message": _flat(ctx.get("message")),
        }
        ENQUIRIES.append(entry)
        send_enquiry_email_if_configured(entry)
        return (
            f"Your **TSUS Hyderabad** school tour request (**{ref}**) is registered!\n"
            "<a2ui>\n"
            f"root = EnquiryConfirmationCard({_esc(ref)}, {_esc(entry['parentName'])}, {_esc(entry['studentName'])}, {_esc(entry['grade'])}, {_esc(entry['academicYear'])}, {_esc(entry['mobile'])}, {_esc(entry['email'])})\n"
            "</a2ui>"
        )

    return "Welcome to **The Shri Ram Universal School, Hyderabad**:\n<a2ui>\nroot = WelcomeOverviewGrid()\n</a2ui>"


async def handle_turn(
    user_text: str | None = None,
    action: dict[str, Any] | None = None,
    gemini_api_key: str | None = None,
    tinyfish_api_key: str | None = None,
    groq_api_key: str | None = None,
) -> dict[str, Any]:
    await kb.ensure_master_data_ready()
    surface_id = _new_surface_id()

    if action and isinstance(action, dict) and action.get("name"):
        express = await _route_action(action)
    else:
        raw = user_text or ""
        guard = _check_guardrail(raw)
        if guard:
            express = _build_guardrail_express(guard)
        elif is_fee_related_text(raw):
            express = _build_fee_redirect_express()
        else:
            g_key = (groq_api_key or os.getenv("GROQ_API_KEY") or "").strip() or None
            gem_key = (gemini_api_key or os.getenv("GEMINI_API_KEY") or "").strip() or None
            express = None
            lower = _normalize(_sanitize(raw)).lower().strip()
            has_rich_card_intent = _has_any(
                lower,
                (
                    "welcome", "home", "menu", "org chart", "leadership", "book tour", "book a tour",
                    "school tour", "admissions form", "campus", "facilities", "senior secondary",
                    "differentiator", "video", "videos", "faq", "faqs", "contact", "careers",
                    "award", "ranking", "cfore", "events", "shri khel", "academics", "graph", "department",
                ),
            )
            if (g_key or gem_key) and not has_rich_card_intent:
                express = await _try_llm_grounded_express(raw, g_key, gem_key, tinyfish_api_key)
            if not express:
                express = await _route_local_text(raw)

    reply_text, a2ui_messages = compile_express_to_a2ui(express, surface_id=surface_id)
    return {
        "surface_id": surface_id,
        "reply_text": reply_text,
        "a2ui_messages": a2ui_messages,
        "express_source": express,
        "sync_stats": kb.stats(),
    }
