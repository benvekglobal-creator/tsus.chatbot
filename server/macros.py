"""Interactive visual A2UI 1.0 @macro components for The Shri Ram Universal School, Hyderabad."""

from __future__ import annotations

import json

from a2ui.builder.v1_0 import (
    Action,
    ActionEvent,
    Button,
    Card,
    ChoicePicker,
    ChoicePickerOption,
    Column,
    DataBinding,
    Divider,
    FunctionCall,
    Image,
    Row,
    Text,
    TextField,
)
from a2ui.transformers.macros import macro

from graph_data import get_knowledge_graph_payload
from tsus_data import (
    ADMISSION_GRADES,
    ADMISSIONS_DOCUMENTS,
    FACILITIES_GALLERY,
    LEARNING_STAGES,
    OFFICIAL_IMAGES,
    ORG_CHART_TIERS,
    SENIOR_STREAMS,
    SHRI_DIFFERENTIATORS,
    SIGNATURE_EVENTS,
    SIGNATURE_PROGRAMMES,
    TESTIMONIALS,
    kb,
)


def _open_url(url: str) -> Action:
    return Action(function_call=FunctionCall(call="openUrl", args={"url": url}))


@macro
def WelcomeOverviewGrid() -> Column:
    """Home overview: 6 clean, editorial photo cards showcasing TSUS Hyderabad."""
    cards = [
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["about_banner"],
                        description="The Shri Ram Universal School Hyderabad Campus",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### About TSUS & 1-4-20"),
                    Text(text="Est. 2017 · CBSE + The Shri Way", variant="caption"),
                    Text(text="🟢 CFORE #2 Hyderabad · GPTW", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="Explore Philosophy →"),
                        action=Action(event=ActionEvent(name="show_about", context={})),
                    ),
                ]
            )
        ),
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["academics_banner"],
                        description="CBSE Academics from Pre-Primary to Grade XII",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### Academics · PK to Gr XII"),
                    Text(text="5 Stages · Science, Commerce & Humanities", variant="caption"),
                    Text(text="🟢 1:11 Ratio · NEP 2020", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="Explore Stages →"),
                        action=Action(event=ActionEvent(name="show_academics", context={})),
                    ),
                ]
            )
        ),
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["diff_wonder_time"],
                        description="Shri Differentiators — Wonder Time, SAP & Sparsh",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### Shri Differentiators"),
                    Text(text="Wonder Time · R&R · Writer's Workshop", variant="caption"),
                    Text(text="🟢 Sparsh · Paryavaran · Dayitv", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="See Programmes →"),
                        action=Action(event=ActionEvent(name="show_differentiators", context={})),
                    ),
                ]
            )
        ),
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["sports_facilities"],
                        description="Verdant Campus, 4.5-Acre Sports & STEAM Labs",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### Campus & Facilities"),
                    Text(text="Thinking Arcade · STEAM · 4.5-Acre Sports", variant="caption"),
                    Text(text="🟢 Financial District, Gachibowli", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="Tour Facilities →"),
                        action=Action(event=ActionEvent(name="show_campus", context={})),
                    ),
                ]
            )
        ),
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["leadership_banner"],
                        description="TSUS Hyderabad Leadership & Career Counselling",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### Leadership & Careers"),
                    Text(text="Founders · Academic Heads · 65+ Univ. Fair", variant="caption"),
                    Text(text="🟢 Interactive Org Chart", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="Meet Leaders →"),
                        action=Action(event=ActionEvent(name="show_leadership", context={})),
                    ),
                ]
            )
        ),
        Card(
            child=Column(
                children=[
                    Image(
                        url=OFFICIAL_IMAGES["school_tour"],
                        description="Admissions 2027-28 — Book a Personalized School Tour",
                        variant="mediumFeature",
                        fit="cover",
                    ),
                    Text(text="#### Admissions 2027–28"),
                    Text(text="Become a Shriite · PK to Grade XII", variant="caption"),
                    Text(text="🟢 Book a School Tour", variant="caption"),
                    Button(
                        variant="primary",
                        child=Text(text="Book Tour / Enquire →"),
                        action=Action(event=ActionEvent(name="start_enquiry", context={})),
                    ),
                ]
            )
        ),
    ]
    return Column(children=cards)


@macro
def AboutTsusCard() -> Card:
    """Clean overview of TSUS Hyderabad philosophy, 1-4-20, values & 9-year journey."""
    return Card(
        child=Column(
            children=[
                Row(
                    align="center",
                    children=[
                        Image(
                            url=OFFICIAL_IMAGES["portrait_jyothi"],
                            description="Rtn. Dr. Jyothi Reddy Ghanta — Founder Principal & Director Education",
                            variant="avatar",
                            fit="cover",
                        ),
                        Column(
                            children=[
                                Text(text="### About The Shri Ram Universal School, Hyderabad"),
                                Text(
                                    text="🟢 #HappySchool · Est. 2017 · 2,100+ Shriites · 200+ Educators",
                                    variant="caption",
                                ),
                                Text(
                                    text="📍 Financial District, Nanakramguda · CFORE #2 in Hyderabad · Great Place To Work®",
                                    variant="caption",
                                ),
                            ]
                        ),
                    ],
                ),
                Image(
                    url=OFFICIAL_IMAGES["story_1_4_20"],
                    description="The Story of 1-4-20 — 1 Purpose, 4 Values, 20 Launch Pads",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(
                    text=(
                        "**The Shri Philosophy:** Built in partnership with **Shri Educare Limited**, TSUS pairs "
                        "the CBSE curriculum with the joyful, child-centred **Shri Way** — anchored in a "
                        "**Three-Way Handshake** between Child, Parent, and Shri Educator."
                    )
                ),
                Text(
                    text=(
                        "**The Story of 1-4-20 (Our Daily Rhythm):**\n"
                        "• **1 Purpose:** Nurture values-driven individuals who pursue their dreams passionately.\n"
                        "• **4 Core Values:** **Integrity** · **Pursuit of Excellence** · **Sensitivity** · **Pride in One's Own Heritage**.\n"
                        "• **20 Launch Pads:** Deliberate everyday actions turning belief into lived character."
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Explore Academics →"),
                            action=Action(event=ActionEvent(name="show_academics", context={})),
                        ),
                        Button(
                            child=Text(text="Awards & Rankings"),
                            action=Action(event=ActionEvent(name="show_achievements", context={})),
                        ),
                        Button(
                            child=Text(text="Meet Leadership"),
                            action=Action(event=ActionEvent(name="show_leadership", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def AcademicsStagesGrid() -> Column:
    """Clean 5-stage visual selector from Elementary (PK–II) to Senior Secondary (XI–XII)."""
    stage_cards = []
    for st in LEARNING_STAGES:
        stage_cards.append(
            Card(
                child=Column(
                    children=[
                        Image(
                            url=st["photo"],
                            description=f"{st['name']} ({st['grades']})",
                            variant="largeFeature",
                            fit="cover",
                        ),
                        Text(text=f"#### {st['name']} · {st['grades']}"),
                        Text(text=f"🟢 {st['badge']}", variant="caption"),
                        Text(text=st["tagline"], variant="caption"),
                        Button(
                            variant="primary",
                            child=Text(text="View Stage →"),
                            action=Action(event=ActionEvent(name="select_stage", context={"stage": st["id"]})),
                        ),
                    ]
                )
            )
        )
    stage_cards.append(
        Row(
            children=[
                Button(
                    variant="primary",
                    child=Text(text="Senior Secondary Streams (XI–XII)"),
                    action=Action(event=ActionEvent(name="show_senior_secondary", context={})),
                ),
                Button(
                    child=Text(text="Career Counselling Cell"),
                    action=Action(event=ActionEvent(name="show_career_cell", context={})),
                ),
                Button(
                    child=Text(text="Book a School Tour"),
                    action=Action(event=ActionEvent(name="start_enquiry", context={})),
                ),
            ]
        )
    )
    return Column(children=stage_cards)


@macro
def StageDetailCard(stage_id: str = "elementary") -> Card:
    """Focused, uncluttered spotlight card for one academic stage."""
    st = next((s for s in LEARNING_STAGES if s["id"] == stage_id), LEARNING_STAGES[0])
    bullets = "\n".join(f"• {h}" for h in st["highlights"])
    return Card(
        child=Column(
            children=[
                Image(
                    url=st["photo"],
                    description=f"{st['name']} at TSUS Hyderabad",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text=f"### {st['name']} ({st['grades']})"),
                Text(text=f"🟢 {st['badge']} · CBSE + The Shri Way", variant="caption"),
                Text(text=f"*{st['tagline']}*"),
                Text(text=bullets),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={"grade": st["grades"]})),
                        ),
                        Button(
                            child=Text(text="All 5 Stages"),
                            action=Action(event=ActionEvent(name="show_academics", context={})),
                        ),
                        Button(
                            child=Text(text="Shri Differentiators"),
                            action=Action(event=ActionEvent(name="show_differentiators", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def SeniorSecondaryCard() -> Column:
    """Grades XI & XII Science, Commerce & Humanities streams + 10 Senior Differentiators."""
    stream_cards = []
    for s in SENIOR_STREAMS:
        stream_cards.append(
            Card(
                child=Column(
                    children=[
                        Image(
                            url=s["photo"],
                            description=s["name"],
                            variant="largeFeature",
                            fit="cover",
                        ),
                        Text(text=f"#### {s['name']}"),
                        Text(text=s["tagline"], variant="caption"),
                        Text(
                            text=(
                                f"• **Core:** {s['core']}\n"
                                f"• **Elective 4:** {s['elective_4']}\n"
                                f"• **Elective 5:** {s['elective_5']}"
                            )
                        ),
                    ]
                )
            )
        )

    diff_card = Card(
        child=Column(
            children=[
                Text(text="### 10 Senior Secondary Shri Differentiators"),
                Text(text="🟢 Career Ready · Future Ready · Life Ready (NEP 2020)", variant="caption"),
                Text(
                    text=(
                        "• **Shri Bizdom** (Entrepreneurship Cell) & **Shri Innoway** (Design Thinking & Innovation)\n"
                        "• **Shri Fin Q** (Financial Literacy) & **Shri Level Up** (Global Human Skills)\n"
                        "• **Shri North Star** (Career Roadmap), **Shri Mpower** (Mentorship) & **Shri Enhance** (Internships)\n"
                        "• **Shri Scholaris Grant** (Merit Grants), **Shri Acumen** (Academic Depth) & **Shri Tribe** (Clubs)"
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Career Counselling & Placements"),
                            action=Action(event=ActionEvent(name="show_career_cell", context={})),
                        ),
                        Button(
                            child=Text(text="Enquire for Grade XI"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={"grade": "Grade 11 (Science / Commerce / Humanities)"})),
                        ),
                    ]
                ),
            ]
        )
    )
    return Column(children=[*stream_cards, diff_card])


@macro
def ShriDifferentiatorsCard() -> Column:
    """Clean visual gallery of TSUS's 6 core Shri Differentiators + Student Signature Programmes."""
    cards = []
    for item in SHRI_DIFFERENTIATORS:
        cards.append(
            Card(
                child=Column(
                    children=[
                        Image(
                            url=item["photo"],
                            description=item["title"],
                            variant="largeFeature",
                            fit="cover",
                        ),
                        Text(text=f"#### {item['title']}"),
                        Text(text=f"🟢 {item['grades']}", variant="caption"),
                        Text(text=item["summary"], variant="caption"),
                    ]
                )
            )
        )

    sig_lines = "\n".join(f"• **{p['title']} ({p['badge']}):** {p['summary']}" for p in SIGNATURE_PROGRAMMES)
    sig_card = Card(
        child=Column(
            children=[
                Text(text="### Student Signature Programmes"),
                Text(text="🟢 Empowering Shriites · Inspiring Change", variant="caption"),
                Text(text=sig_lines),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Signature Events & Clubs"),
                            action=Action(event=ActionEvent(name="show_events", context={})),
                        ),
                        Button(
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                    ]
                ),
            ]
        )
    )
    return Column(children=[*cards, sig_card])


@macro
def CampusFacilitiesGallery() -> Column:
    """Responsive photo showcase of TSUS Hyderabad's Financial District campus & facilities."""
    cards = []
    for fac in FACILITIES_GALLERY:
        cards.append(
            Card(
                child=Column(
                    children=[
                        Image(
                            url=fac["photo"],
                            description=fac["title"],
                            variant="largeFeature",
                            fit="cover",
                        ),
                        Text(text=f"#### {fac['title']}"),
                        Text(text=fac["subtitle"], variant="caption"),
                    ]
                )
            )
        )
    actions = Row(
        children=[
            Button(
                variant="primary",
                child=Text(text="Safety, Medical & AC Buses"),
                action=Action(event=ActionEvent(name="show_transport_safety", context={})),
            ),
            Button(
                child=Text(text="Book Campus Tour"),
                action=Action(event=ActionEvent(name="start_enquiry", context={})),
            ),
            Button(
                child=Text(text="Google Maps ↗"),
                action=_open_url(kb.contacts["maps_url"]),
            ),
        ]
    )
    return Column(children=[*cards, actions])


@macro
def EventsAndSportsCard() -> Column:
    """Clean photo showcase of Shri Signature Events, 4 Houses & 4.5-Acre Sports."""
    cards = []
    for ev in SIGNATURE_EVENTS:
        cards.append(
            Card(
                child=Column(
                    children=[
                        Image(
                            url=ev["photo"],
                            description=ev["title"],
                            variant="largeFeature",
                            fit="cover",
                        ),
                        Text(text=f"#### {ev['title']}"),
                        Text(text=ev["subtitle"], variant="caption"),
                    ]
                )
            )
        )
    house_card = Card(
        child=Column(
            children=[
                Text(text="### 4-House System & 4.5-Acre Sports Programme"),
                Text(text="🟢 Best Sports School (Sports Champ India) · Splink Pro AI Excellence Award", variant="caption"),
                Text(
                    text=(
                        "• **Four Houses:** **Abhay** (Red) · **Lakshya** (Green) · **Dhairya** (Blue) · **Nishchay** (Yellow)\n"
                        "• **Sports Offered:** Soccer, Cricket, Basketball, Skating, Yoga, Taekwondo, Athletics, Chess, Handball & Throwball\n"
                        "• **Dedicated Coaching:** Experienced physical educators partnered with a specialized Sport Education Company."
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="See National Awards"),
                            action=Action(event=ActionEvent(name="show_achievements", context={})),
                        ),
                        Button(
                            child=Text(text="Watch Campus Films"),
                            action=Action(event=ActionEvent(name="show_videos", context={})),
                        ),
                    ]
                ),
            ]
        )
    )
    return Column(children=[*cards, house_card])


@macro
def AchievementsShowcaseCard() -> Card:
    """TSUS Hyderabad's CFORE rankings, institutional awards & student honours."""
    return Card(
        child=Column(
            children=[
                Image(
                    url=OFFICIAL_IMAGES["award_cfore"],
                    description="CFORE Ranked No. 2 in Hyderabad & No. 15 in India",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Rankings & Achievements — Reaching for the Stars"),
                Text(text="🟢 CFORE Ranked #2 in Hyderabad & #15 in India · Great Place To Work®", variant="caption"),
                Text(
                    text=(
                        "**Institutional Honours:**\n"
                        "• **CFORE Best Day Co-Ed Schools:** **No. 2 in Hyderabad** & **No. 15 in India**\n"
                        "• **ET Tech X Brainfeed:** School Excellence Award & Trailblazer School of the Year\n"
                        "• **FICCI ARISE:** Special Recognition for Outstanding Teacher Development\n"
                        "• **Better by Design & T-Works:** Culture of Innovation Award · **I.I.M.U.N.:** Best School Delegation\n\n"
                        "**Shriites Shining Globally (2025–27):**\n"
                        "• **UK Maths Trust:** Arjun Rao — Gold Certificate (**Top 5% Worldwide**)\n"
                        "• **Global Essay Prizes:** Lumiere Scholars ($1,000 & $500 grants) & John Locke Institute 2026 Shortlist\n"
                        "• **Entrepreneurship:** Team CATALYST (Gr XI) — 1st Runner-Up, Study Australia Challenge\n"
                        "• **Sports Champions:** AITA Top 300 Tennis, National Taekwondo & Kickboxing medallists, FIDE 1646 Chess"
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Career & University Offers"),
                            action=Action(event=ActionEvent(name="show_career_cell", context={})),
                        ),
                        Button(
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def LeadershipOrgChartCard(focus: str = "all") -> Card:
    """Interactive filterable hierarchical Org Chart with verified portraits."""
    payload = json.dumps({"focus": focus or "all", "tiers": ORG_CHART_TIERS}, ensure_ascii=False)
    return Card(
        child=Column(
            children=[
                Text(text="### TSUS Hyderabad Leadership Org Chart"),
                Text(text="🟢 Tap any leader to read their full profile & credentials", variant="caption"),
                Text(text=f"ORGCHART::{payload}"),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="About TSUS Philosophy"),
                            action=Action(event=ActionEvent(name="show_about", context={})),
                        ),
                        Button(
                            child=Text(text="Educator Careers (#LookUp)"),
                            action=Action(event=ActionEvent(name="show_careers", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def CareerCounsellingCard() -> Card:
    """Career Counselling Cell, Shri Disha, Job Shadowing & verified Alumni University Offers."""
    return Card(
        child=Column(
            children=[
                Image(
                    url=OFFICIAL_IMAGES["career_fair"],
                    description="Shri Disha Career Day & 65+ University Fair",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Career Counselling Cell (Grades IX – XII)"),
                Text(text="🟢 65+ Universities Fair · 9+ Job Shadowing Domains · 100% Personalised Guidance", variant="caption"),
                Text(
                    text=(
                        "**Continuous 4-Year Career Journey:**\n"
                        "• **Mandatory Job Shadowing:** Real-world immersion across Psychology, Aviation, Finance, Design, Data Science, Biotech & Hospitality.\n"
                        "• **Shri Disha Career Day:** 12 parallel expert sessions + direct interaction with 65+ visiting universities.\n"
                        "• **Application Readiness:** 1-on-1 counselling, SOPs, LoRs, resume workshops & mock interviews.\n\n"
                        "**Verified Alumni University Offers:**\n"
                        "• **Global:** UC San Diego (USA), Univ. of Washington, Univ. of Toronto, Univ. of Michigan, Australian National Univ., Univ. of Adelaide\n"
                        "• **India:** O.P. Jindal Global Univ., Mahindra Univ., Christ Univ., PES Univ., Atlas SkillTech, Strate Design"
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Senior Secondary Streams"),
                            action=Action(event=ActionEvent(name="show_senior_secondary", context={})),
                        ),
                        Button(
                            child=Text(text="Book Admissions Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def CampusVideosCard() -> Column:
    """Official TSUS Hyderabad YouTube films & concise Parent/Student voices."""
    video_cards = []
    for v in kb.videos[:4]:
        video_cards.append(
            Card(
                child=Column(
                    children=[
                        Text(text=f"VIDEO::{v['id']}"),
                        Text(text=f"#### {v['title']}"),
                        Text(text="Official TSUS Hyderabad Film · Tap to play", variant="caption"),
                    ]
                )
            )
        )
    voices = "\n".join(f"• **{t['name']}** *({t['role']})* — \"{t['quote']}\"" for t in TESTIMONIALS)
    voice_card = Card(
        child=Column(
            children=[
                Text(text="### Reflections of Happiness & Excellence"),
                Text(text=voices),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                        Button(
                            child=Text(text="Official YouTube ↗"),
                            action=_open_url(kb.contacts["youtube_channel"]),
                        ),
                    ]
                ),
            ]
        )
    )
    return Column(children=[*video_cards, voice_card])


@macro
def TransportSafetyCard(focus: str = "all") -> Card:
    """AC GPS/CCTV school buses, 2-nurse infirmary, hygiene & nutritious meal programme."""
    photo = OFFICIAL_IMAGES["transport"] if focus == "transport" else OFFICIAL_IMAGES["infirmary"]
    return Card(
        child=Column(
            children=[
                Image(
                    url=photo,
                    description="TSUS Hyderabad AC GPS Buses & Campus Medical Care",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Campus Safety, Medical Care, Meals & AC Transport"),
                Text(text="🟢 CCTV & GPS AC Buses · 2 Full-Time Nurses · On-Campus Ambulance", variant="caption"),
                Text(
                    text=(
                        "• **AC GPS Transport:** Air-conditioned buses covering major Hyderabad hubs with live GPS tracking & onboard CCTV.\n"
                        "• **Medical & Emergency Care:** Well-equipped infirmary with **2 qualified nurses**, an **on-campus ambulance**, and tie-ups with **KIMS & Rainbow Hospitals**.\n"
                        "• **Staff Verification & Training:** Full background checks + mandatory **POSH, POCSO & disaster management** training.\n"
                        "• **Hygiene & Nutrition:** Daily evening fumigation, twice-weekly deep cleaning, optional nutritionist-curated breakfast/lunch & healthy no-sweets birthday policy."
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Tour Campus Facilities"),
                            action=Action(event=ActionEvent(name="show_campus", context={})),
                        ),
                        Button(
                            child=Text(text="Call +91 9014039119"),
                            action=_open_url(f"tel:{kb.contacts['phone_tel']}"),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def CareersCard() -> Card:
    """Great Place To Work educator culture (#LookUp), Evaraa Card & active job openings."""
    return Card(
        child=Column(
            children=[
                Image(
                    url=OFFICIAL_IMAGES["careers_hero"],
                    description="Careers at TSUS Hyderabad — #LookUp",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Careers — Join the Shri Family (#LookUp)"),
                Text(text="🟢 Great Place To Work® Certified · Respect · Growth · Impact", variant="caption"),
                Text(
                    text=(
                        "**Why Shri Educators Love TSUS:**\n"
                        "• **Evaraa Card:** Exclusive discounts across health, dining, wellness & lifestyle for staff and families.\n"
                        "• **Wellbeing First:** *Wellness on Pedals* cycling station, *Walkanda*, annual health checks & counselling.\n"
                        "• **Growth & Celebration:** Immersion training, SEL workshops, *Shri Milaap*, *Aap Anmol Hai* & staff outings.\n\n"
                        "**Current Openings:** Pre-Primary HRT (PPTC/NTT), Primary (Math, English, Hindi, Telugu), Middle/Senior (English, Physics, Chemistry, Biology, Social Studies, Telugu, Economics, Business Studies), Music, Basketball Coach, Assistant Librarian & GM–HR."
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Apply on TSUS Careers ↗"),
                            action=_open_url(kb.contacts["careers_url"]),
                        ),
                        Button(
                            child=Text(text="Email Resume"),
                            action=_open_url(f"mailto:{kb.contacts['email']}"),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def FaqDirectoryCard(topic: str = "") -> Column:
    """Clean, topic-filterable Official FAQs."""
    topics = ["All", "Admissions", "Academics", "Campus & Timings", "Safety & Transport"]
    active = topic if topic in topics else "All"
    items = kb.faqs if active == "All" else [f for f in kb.faqs if f["topic"] == active]

    filter_row = Row(
        children=[
            Button(
                variant="primary" if active == t else "default",
                child=Text(text=t),
                action=Action(event=ActionEvent(name="show_faqs", context={"topic": "" if t == "All" else t})),
            )
            for t in topics
        ]
    )

    faq_cards = [
        Card(
            child=Column(
                children=[
                    Text(text=f"#### {f['q']}"),
                    Text(text=f"🟢 {f['topic']}", variant="caption"),
                    Text(text=f["a"]),
                ]
            )
        )
        for f in items[:6]
    ]

    footer = Row(
        children=[
            Button(
                variant="primary",
                child=Text(text="Book a School Tour"),
                action=Action(event=ActionEvent(name="start_enquiry", context={})),
            ),
            Button(
                child=Text(text="Contacts & Documents"),
                action=Action(event=ActionEvent(name="show_contacts", context={})),
            ),
        ]
    )
    return Column(children=[filter_row, *faq_cards, footer])


@macro
def AdmissionsTourForm(default_grade: str = "Grade 1 (6 yrs)") -> Card:
    """Interactive in-chat Book a School Tour & Admissions 2027-28 Enquiry Form."""
    return Card(
        child=Column(
            children=[
                Image(
                    url=OFFICIAL_IMAGES["admissions_hero"],
                    description="Become a Shriite — Admissions 2027-28",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Book a School Tour · Admissions 2027–28"),
                Text(text="🟢 Personalized campus walkthrough & parent–child interaction · PK to Grade XII", variant="caption"),
                ChoicePicker(
                    label="Academic Year",
                    display_style="chips",
                    value=DataBinding(path="/enquiry/academicYear"),
                    options=[
                        ChoicePickerOption(label="AY 2027–28", value="2027–28"),
                        ChoicePickerOption(label="AY 2026–27 (Mid-Term)", value="2026–27"),
                    ],
                ),
                ChoicePicker(
                    label="Target Grade",
                    display_style="chips",
                    value=DataBinding(path="/enquiry/grade"),
                    options=[ChoicePickerOption(label=g, value=g) for g in ADMISSION_GRADES],
                ),
                TextField(
                    label="Parent Name *",
                    placeholder="Full name",
                    value=DataBinding(path="/enquiry/parentName"),
                ),
                TextField(
                    label="Child's Name *",
                    placeholder="Student name",
                    value=DataBinding(path="/enquiry/studentName"),
                ),
                TextField(
                    label="Mobile Number *",
                    placeholder="+91 98765 43210",
                    value=DataBinding(path="/enquiry/mobile"),
                ),
                TextField(
                    label="Email Address *",
                    placeholder="parent@example.com",
                    value=DataBinding(path="/enquiry/email"),
                ),
                TextField(
                    label="Questions or Preferred Visit Day (Optional)",
                    placeholder="e.g. Transport route, Science stream, Saturday visit",
                    value=DataBinding(path="/enquiry/message"),
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Confirm School Tour Request →"),
                            action=Action(
                                event=ActionEvent(
                                    name="confirm_enquiry",
                                    context={
                                        "academicYear": DataBinding(path="/enquiry/academicYear"),
                                        "grade": DataBinding(path="/enquiry/grade"),
                                        "parentName": DataBinding(path="/enquiry/parentName"),
                                        "studentName": DataBinding(path="/enquiry/studentName"),
                                        "mobile": DataBinding(path="/enquiry/mobile"),
                                        "email": DataBinding(path="/enquiry/email"),
                                        "message": DataBinding(path="/enquiry/message"),
                                    },
                                )
                            ),
                        ),
                        Button(
                            child=Text(text="Call +91 9014039119"),
                            action=_open_url(f"tel:{kb.contacts['phone_tel']}"),
                        ),
                        Button(
                            child=Text(text="WhatsApp"),
                            action=_open_url(kb.contacts["whatsapp_url"]),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def EnquiryConfirmationCard(
    ref_code: str,
    parent_name: str,
    student_name: str,
    grade: str,
    academic_year: str,
    mobile: str,
    email: str,
) -> Card:
    """Clean confirmation card after submitting an admissions/tour request."""
    return Card(
        child=Column(
            children=[
                Text(text=f"### ✓ School Tour Request Registered · {ref_code}"),
                Text(text=f"🟢 Admissions Team Notified · AY {academic_year}", variant="caption"),
                Text(
                    text=(
                        f"Thank you, **{parent_name}**! We've logged your tour & admissions enquiry for "
                        f"**{student_name}** (**{grade}**).\n\n"
                        f"• **Reference:** `{ref_code}`\n"
                        f"• **Contact:** {mobile} · {email}\n"
                        f"• **Next Step:** Our Admissions Team will reach out to confirm your personalized interaction & campus tour slot."
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Admission Documents"),
                            action=Action(event=ActionEvent(name="show_contacts", context={})),
                        ),
                        Button(
                            child=Text(text="Explore Campus"),
                            action=Action(event=ActionEvent(name="show_campus", context={})),
                        ),
                        Button(
                            child=Text(text="Call Admissions"),
                            action=_open_url(f"tel:{kb.contacts['phone_tel']}"),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def ContactAndDocumentsCard() -> Card:
    """Contacts, Google Maps, School Timings, Age Criteria & Admission Documents."""
    c = kb.contacts
    docs = "\n".join(f"• {d}" for d in ADMISSIONS_DOCUMENTS)
    return Card(
        child=Column(
            children=[
                Image(
                    url=OFFICIAL_IMAGES["contact_campus"],
                    description="TSUS Hyderabad Financial District Campus",
                    variant="largeFeature",
                    fit="cover",
                ),
                Text(text="### Contacts, Campus Location & Admission Checklist"),
                Text(text=f"🟢 {c['timings']}", variant="caption"),
                Text(
                    text=(
                        f"• **Phone / WhatsApp:** **{c['phone']}** · **Email:** **{c['email']}**\n"
                        f"• **Address:** {c['address']}\n"
                        f"• **Age Criteria (as on 30 June):** Pyaare Kadam (PP1) — 4 yrs · Badhte Kadam (PP2) — 5 yrs · Grade 1 — 6 yrs\n\n"
                        f"**Documents Required for Admission:**\n{docs}"
                    )
                ),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                        Button(
                            child=Text(text="WhatsApp"),
                            action=_open_url(c["whatsapp_url"]),
                        ),
                        Button(
                            child=Text(text="Call +91 9014039119"),
                            action=_open_url(f"tel:{c['phone_tel']}"),
                        ),
                        Button(
                            child=Text(text="Google Maps ↗"),
                            action=_open_url(c["maps_url"]),
                        ),
                        Button(
                            child=Text(text="Mandatory Disclosures ↗"),
                            action=_open_url(c["disclosures_url"]),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def DirectQuestionCard(
    question: str,
    title: str,
    body: str,
    badge: str = "TSUS Hyderabad · Official Knowledge Repo",
    photo_key: str = "about_banner",
) -> Card:
    """Clean, uncluttered Q&A card with contextual verified photography."""
    photo_url = OFFICIAL_IMAGES.get(photo_key, OFFICIAL_IMAGES["about_banner"])
    is_portrait = photo_key.startswith("portrait_")
    children: list = []
    if is_portrait:
        children.append(
            Row(
                align="center",
                children=[
                    Image(url=photo_url, description=title, variant="avatar", fit="cover"),
                    Column(
                        children=[
                            Text(text=f"### {title}"),
                            Text(text=f"🟢 {badge}", variant="caption"),
                        ]
                    ),
                ],
            )
        )
    else:
        children.append(Image(url=photo_url, description=title, variant="largeFeature", fit="cover"))
        children.append(Text(text=f"### {title}"))
        children.append(Text(text=f"🟢 {badge}", variant="caption"))

    children.append(Text(text=body))
    children.append(Divider())
    children.append(
        Row(
            children=[
                Button(
                    variant="primary",
                    child=Text(text="Book a School Tour"),
                    action=Action(event=ActionEvent(name="start_enquiry", context={})),
                ),
                Button(
                    child=Text(text="Leadership Org Chart") if is_portrait else Text(text="Explore Academics"),
                    action=Action(
                        event=ActionEvent(
                            name="show_leadership" if is_portrait else "show_academics",
                            context={},
                        )
                    ),
                ),
                Button(
                    child=Text(text="WhatsApp"),
                    action=_open_url(kb.contacts["whatsapp_url"]),
                ),
                Button(
                    child=Text(text="Call +91 9014039119"),
                    action=_open_url(f"tel:{kb.contacts['phone_tel']}"),
                ),
            ]
        )
    )
    return Card(child=Column(children=children))


@macro
def OutOfScopeGuardrailCard(reason: str = "off_topic") -> Card:
    """Warm, polite guardrail keeping conversations strictly within TSUS Hyderabad."""
    msg = (
        "I only share verified details about **The Shri Ram Universal School, Hyderabad** and do not comment on other schools."
        if reason == "competitor"
        else "I'm dedicated exclusively to helping parents, students, and educators with **The Shri Ram Universal School, Hyderabad**."
    )
    return Card(
        child=Column(
            children=[
                Text(text="### Here to Help With TSUS Hyderabad"),
                Text(text="🟢 Official Admissions & Parent Concierge", variant="caption"),
                Text(text=f"{msg}\n\nExplore any topic below or ask about our CBSE academics, Shri Differentiators, campus, leadership, or admissions:"),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Home Overview"),
                            action=Action(event=ActionEvent(name="show_home", context={})),
                        ),
                        Button(
                            child=Text(text="Academics (PK–XII)"),
                            action=Action(event=ActionEvent(name="show_academics", context={})),
                        ),
                        Button(
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


@macro
def KnowledgeGraphCard(focus: str = "all") -> Card:
    """Interactive Department-wise, Org Structure & Programme Knowledge Graph."""
    data = get_knowledge_graph_payload(focus_group=focus or "all")
    payload = json.dumps(data, ensure_ascii=False)
    stats = data["stats"]
    return Card(
        child=Column(
            children=[
                Text(text="### TSUS Hyderabad · Knowledge Graph"),
                Text(
                    text=f"🟢 {stats['nodes']} Nodes · {stats['edges']} Typed Links · Department-Wise & Org Structure Map",
                    variant="caption",
                ),
                Text(text=f"GRAPH::{payload}"),
                Divider(),
                Row(
                    children=[
                        Button(
                            variant="primary",
                            child=Text(text="Org Chart"),
                            action=Action(event=ActionEvent(name="show_leadership", context={})),
                        ),
                        Button(
                            child=Text(text="Explore Academics"),
                            action=Action(event=ActionEvent(name="show_academics", context={})),
                        ),
                        Button(
                            child=Text(text="Book a School Tour"),
                            action=Action(event=ActionEvent(name="start_enquiry", context={})),
                        ),
                    ]
                ),
            ]
        )
    )


ALL_MACROS = [
    WelcomeOverviewGrid,
    AboutTsusCard,
    AcademicsStagesGrid,
    StageDetailCard,
    SeniorSecondaryCard,
    ShriDifferentiatorsCard,
    CampusFacilitiesGallery,
    EventsAndSportsCard,
    AchievementsShowcaseCard,
    LeadershipOrgChartCard,
    CareerCounsellingCard,
    CampusVideosCard,
    TransportSafetyCard,
    CareersCard,
    FaqDirectoryCard,
    AdmissionsTourForm,
    EnquiryConfirmationCard,
    ContactAndDocumentsCard,
    DirectQuestionCard,
    OutOfScopeGuardrailCard,
    KnowledgeGraphCard,
]
