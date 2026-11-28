"""Verified Knowledge Repository Data Store & Search Engine for The Shri Ram Universal School, Hyderabad."""

from __future__ import annotations

import json
import logging
import os
import re
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger("tsus.data")

IST = timezone(timedelta(hours=5, minutes=30))
IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

ROOT_DIR = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = Path(__file__).resolve().parent / "data" / "tsus_snapshot.json"
KB_JSON_PATH = ROOT_DIR / "knowledge_repo" / "tsus_knowledge_base.json"
IMAGES_DIR = ROOT_DIR / "knowledge_repo" / "images"

TINYFISH_SEARCH_URL = "https://api.tinyfish.ai/v1/search"
TINYFISH_FETCH_URL = "https://api.tinyfish.ai/v1/fetch"

# Local reliable paths served by FastAPI from /images/...
OFFICIAL_IMAGES: dict[str, str] = {
    "logo_main": "/images/branding/tsus_gptw_logo_horizontal.png",
    "logo_crest": "/images/branding/tsus_shri_crest.png",
    "logo_favicon": "/images/branding/tsus_favicon_512.png",
    "logo_gptw": "/images/branding/gptw_certified_badge.png",
    "story_1_4_20": "/images/branding/story_1_4_20_banner.jpg",
    "about_banner": "/images/campus_and_facilities/campus_about_banner.jpg",
    "about_happy": "/images/campus_and_facilities/campus_happy_school.jpg",
    "values_hero": "/images/campus_and_facilities/values_hero_campus.jpg",
    "our_journey": "/images/campus_and_facilities/our_journey_campus.jpg",
    "facilities_banner": "/images/campus_and_facilities/facilities_campus_banner.jpg",
    "thinking_arcade": "/images/campus_and_facilities/facility_thinking_arcade.jpg",
    "wonder_spaces": "/images/campus_and_facilities/facility_wonder_spaces.jpg",
    "learning_dens": "/images/campus_and_facilities/facility_learning_dens_library.jpg",
    "music_room": "/images/campus_and_facilities/facility_music_room.jpg",
    "sports_facilities": "/images/campus_and_facilities/facility_sports_4_5_acres.jpg",
    "steam_lab": "/images/campus_and_facilities/facility_steam_lab.jpg",
    "science_labs": "/images/campus_and_facilities/facility_science_labs.jpg",
    "multipurpose_hall": "/images/campus_and_facilities/facility_multipurpose_hall.jpg",
    "play_zone": "/images/campus_and_facilities/facility_play_zone.jpg",
    "transport": "/images/campus_and_facilities/facility_ac_gps_transport.jpg",
    "infirmary": "/images/campus_and_facilities/facility_infirmary_medical.jpg",
    "dance_room": "/images/campus_and_facilities/facility_dance_room.jpg",
    "computer_lab": "/images/campus_and_facilities/facility_computer_labs.jpg",
    "contact_campus": "/images/campus_and_facilities/contact_campus_reception.jpg",
    "academics_banner": "/images/academics_and_stages/academics_curriculum_banner.jpg",
    "academics_classroom": "/images/academics_and_stages/academics_experiential_classroom.jpg",
    "stage_elementary": "/images/academics_and_stages/stage_01_elementary_pk_g2.jpg",
    "stage_primary": "/images/academics_and_stages/stage_02_primary_g3_g5.jpg",
    "stage_middle": "/images/academics_and_stages/stage_03_middle_g6_g8.jpg",
    "stage_secondary": "/images/academics_and_stages/stage_04_secondary_g9_g10.jpg",
    "stage_senior_secondary": "/images/academics_and_stages/stage_05_senior_secondary_g11_g12.jpg",
    "sr_sec_commerce": "/images/academics_and_stages/sr_sec_commerce_stream.jpg",
    "sr_sec_science": "/images/academics_and_stages/sr_sec_science_stream.jpg",
    "sr_sec_humanities": "/images/academics_and_stages/sr_sec_humanities_stream.jpg",
    "career_counselling": "/images/academics_and_stages/career_counselling_cell.jpg",
    "career_fair": "/images/academics_and_stages/career_university_fair.jpg",
    "admissions_hero": "/images/academics_and_stages/admissions_become_shriite.jpg",
    "school_tour": "/images/academics_and_stages/admissions_book_school_tour.jpg",
    "faqs_banner": "/images/academics_and_stages/admissions_faqs_banner.jpg",
    "diff_banner": "/images/differentiators_and_programmes/shri_differentiators_banner.jpg",
    "diff_wonder_time": "/images/differentiators_and_programmes/diff_wonder_time.jpg",
    "diff_ecp": "/images/differentiators_and_programmes/diff_ecp_sustainability.jpg",
    "diff_research": "/images/differentiators_and_programmes/diff_research_referral.jpg",
    "diff_writers": "/images/differentiators_and_programmes/diff_writers_workshop.jpg",
    "diff_sap": "/images/differentiators_and_programmes/diff_student_advisory_sap.jpg",
    "diff_reading": "/images/differentiators_and_programmes/diff_shri_reading.jpg",
    "sig_prog_banner": "/images/differentiators_and_programmes/signature_programmes_banner.jpg",
    "prog_sparsh": "/images/differentiators_and_programmes/prog_shri_sparsh.png",
    "prog_paryavaran": "/images/differentiators_and_programmes/prog_shri_paryavaran.png",
    "prog_dayitv": "/images/differentiators_and_programmes/prog_shri_dayitv.png",
    "day_of_shriite": "/images/differentiators_and_programmes/day_in_life_of_shriite.jpg",
    "events_banner": "/images/events_and_gallery/signature_events_banner.jpg",
    "event_form_evening": "/images/events_and_gallery/event_form_evenings.jpg",
    "event_shri_khel": "/images/events_and_gallery/event_shri_khel_sports.jpg",
    "event_all_about": "/images/events_and_gallery/event_all_about_series.jpg",
    "event_founders_day": "/images/events_and_gallery/event_founders_day.jpg",
    "event_shri_utsav": "/images/events_and_gallery/event_shri_utsav.jpg",
    "event_colloquium": "/images/events_and_gallery/event_shri_colloquium_mun.jpg",
    "event_ted_ed": "/images/events_and_gallery/event_ted_ed_club.jpg",
    "event_kalamanch": "/images/events_and_gallery/event_shri_kalamanch_art.jpg",
    "gallery_hero": "/images/events_and_gallery/gallery_hero.jpg",
    "careers_hero": "/images/events_and_gallery/careers_shri_educators.jpg",
    "careers_culture": "/images/events_and_gallery/careers_work_culture.jpg",
    "leadership_banner": "/images/leadership/leadership_banner.jpg",
    "portrait_sindhura": "/images/leadership/leader_sindhura_indukuri.png",
    "portrait_aishwarya": "/images/leadership/leader_aishwarya_kurra.png",
    "portrait_jyothi": "/images/leadership/leader_dr_jyothi_reddy.png",
    "portrait_jyothi_desk": "/images/leadership/leader_dr_jyothi_reddy_desk.jpg",
    "portrait_usha": "/images/leadership/leader_usha_ramaswamy.png",
    "portrait_nirupama": "/images/leadership/leader_nirupama_katikaneni.png",
    "portrait_shweta": "/images/leadership/leader_shweta_vaze.jpg",
    "portrait_sandhya": "/images/leadership/leader_sandhya_mallareddy.jpg",
    "portrait_pushpa": "/images/leadership/leader_pushpa_upadhyaya.jpg",
    "portrait_nisha": "/images/leadership/leader_nisha_chander.jpg",
    "portrait_sarath": "/images/leadership/leader_sarath_chandra.jpg",
    "achievements_hero": "/images/achievements/achievements_hero.jpg",
    "award_cfore": "/images/achievements/award_cfore_rank2_hyd.jpg",
    "award_tworks": "/images/achievements/award_tworks_innovation.png",
    "award_iimun": "/images/achievements/award_iimun_best_delegation.png",
}

CONTACTS: dict[str, str] = {
    "school_name": "The Shri Ram Universal School, Hyderabad",
    "short_name": "TSUS, Hyderabad",
    "phone": "+91 9014039119",
    "phone_tel": "+919014039119",
    "whatsapp_phone": "+91 9014039119",
    "whatsapp_digits": "919014039119",
    "whatsapp_url": "https://web.whatsapp.com/send?phone=919014039119&text=Hello%20TSUS%20Hyderabad%20Admissions%20Team%2C%20I%20would%20like%20to%20know%20more%20about%20admissions.",
    "email": "contactus@tsushyderabad.com",
    "address": "2-59/1/JM/104, Financial District, Nanakramguda, Gachibowli, Serilingampally, Hyderabad – 500032",
    "maps_url": "https://www.google.com/maps/search/?api=1&query=The+Shri+Ram+Universal+School+Financial+District+Nanakramguda+Hyderabad",
    "website": "https://tsushyderabad.com/",
    "tour_url": "https://tsushyderabad.com/admissions/book-a-school-tour/",
    "disclosures_url": "https://tsushyderabad.com/mandatory-public-disclosure/",
    "careers_url": "https://tsushyderabad.com/careers/",
    "timings": "8:20 AM – 3:10 PM (Mon–Fri · Alternate Saturdays for Gr VIII–XI)",
    "youtube_channel": "https://www.youtube.com/@theshriramuniversalschoolh6403",
    "instagram": "https://www.instagram.com/tsushyderabad/",
    "linkedin": "https://www.linkedin.com/company/the-shri-ram-universal-school-hyderabad",
}

LEARNING_STAGES: list[dict[str, Any]] = [
    {
        "id": "elementary",
        "name": "Elementary School",
        "grades": "PK to Grade II",
        "tagline": "Little hands, big explorations — learning through action.",
        "badge": "Play-Based · 1:11 Ratio + Didi",
        "photo": OFFICIAL_IMAGES["stage_elementary"],
        "highlights": [
            "Play-based, child-centred curriculum across Nav Kadam (NK), Pyaare Kadam (PK), Badhte Kadam (BK), Grades I & II.",
            "Daily Wonder Time, sensory role-play, seasonal learning, art & outdoor Play Zone.",
            "Warm 1:11 ratio with a dedicated didi in every Pre-Primary section.",
        ],
    },
    {
        "id": "primary",
        "name": "Primary School",
        "grades": "Grades III to V",
        "tagline": "Curiosity takes root, confidence blossoms, love for learning takes flight.",
        "badge": "R&R · Writer's Workshop",
        "photo": OFFICIAL_IMAGES["stage_primary"],
        "highlights": [
            "Experiential CBSE + Shri Way pedagogy connecting concepts to real life.",
            "Signature Writer's Workshop (Gr IV–V), Research & Referral (R&R), and Shri Reading Programme.",
            "Continuous evaluation focused on Understanding, Application, and Effort.",
        ],
    },
    {
        "id": "middle",
        "name": "Middle School",
        "grades": "Grades VI to VIII",
        "tagline": "Where your child takes center stage in their own learning journey.",
        "badge": "Robotics & AI · SAP · Ei CARES",
        "photo": OFFICIAL_IMAGES["stage_middle"],
        "highlights": [
            "Hands-on Science Labs, Robotics with Embedded AI, and Ei CARES assessments.",
            "Student Advisory Programme (SAP) building self-awareness and resilience.",
            "Second language options including Hindi, Telugu, French & Spanish.",
        ],
    },
    {
        "id": "secondary",
        "name": "Secondary School",
        "grades": "Grades IX & X",
        "tagline": "Shaping minds, shaping futures, shaping the world.",
        "badge": "CBSE Boards · Career Cell",
        "photo": OFFICIAL_IMAGES["stage_secondary"],
        "highlights": [
            "Rigorous CBSE Board preparation paired with inquiry, research & mentorship.",
            "Dedicated Career Counselling Cell, Shri Disha Career Day & 65+ University Fair.",
            "Community leadership via Shri Dayitv, Interact Club & TED-Ed Student Talks.",
        ],
    },
    {
        "id": "senior_secondary",
        "name": "Senior Secondary",
        "grades": "Grades XI & XII",
        "tagline": "Career Ready, Future Ready & Life Ready!",
        "badge": "Science · Commerce · Humanities",
        "photo": OFFICIAL_IMAGES["stage_senior_secondary"],
        "highlights": [
            "Three NEP 2020-aligned CBSE streams: Science, Commerce & Humanities with flexible electives.",
            "10 Senior Shri Differentiators: Shri Bizdom, Shri Fin Q, Shri North Star, Shri Scholaris Grant & Shri Innoway.",
            "Mandatory Job Shadowing across 9+ domains & global university offers (UC San Diego, U of Toronto, ANU, OP Jindal).",
        ],
    },
]

SENIOR_STREAMS: list[dict[str, Any]] = [
    {
        "id": "science",
        "name": "Science Stream",
        "tagline": "From DNA to A.I. — embrace the world of sciences.",
        "photo": OFFICIAL_IMAGES["sr_sec_science"],
        "core": "English · Physics · Chemistry",
        "elective_4": "Biology / Mathematics / Entrepreneurship / Applied Math",
        "elective_5": "Economics / Informatics Practices / PE / Legal Studies / Psychology",
    },
    {
        "id": "commerce",
        "name": "Commerce Stream",
        "tagline": "Master Finance, Business, Governance & Enterprise.",
        "photo": OFFICIAL_IMAGES["sr_sec_commerce"],
        "core": "English · Business Studies · Accountancy",
        "elective_4": "Applied Math / Mathematics / Entrepreneurship",
        "elective_5": "Economics / Informatics Practices / PE / Legal Studies / Psychology",
    },
    {
        "id": "humanities",
        "name": "Humanities Stream",
        "tagline": "Explore Human Evolution, Society & World Cultures.",
        "photo": OFFICIAL_IMAGES["sr_sec_humanities"],
        "core": "English · Psychology · Political Science",
        "elective_4": "Applied Math / Mathematics / Entrepreneurship",
        "elective_5": "Economics / Informatics Practices / PE / Legal Studies / Psychology",
    },
]

SHRI_DIFFERENTIATORS: list[dict[str, str]] = [
    {
        "title": "Wonder Time",
        "grades": "Elementary",
        "summary": "Sensory discovery studio where young learners observe, experiment & draw their own conclusions.",
        "photo": OFFICIAL_IMAGES["diff_wonder_time"],
    },
    {
        "title": "Research & Referral",
        "grades": "Primary & Middle",
        "summary": "360-degree inquiry into literature, people, performing & visual arts beyond textbooks.",
        "photo": OFFICIAL_IMAGES["diff_research"],
    },
    {
        "title": "Writer's Workshop",
        "grades": "Grades IV & V",
        "summary": "From brainstorming and drafting to revision and publishing original student stories.",
        "photo": OFFICIAL_IMAGES["diff_writers"],
    },
    {
        "title": "Environment Consciousness (ECP)",
        "grades": "All Grades",
        "summary": "Practical sustainability action — Earth Day, conservation drives & eco-friendly living.",
        "photo": OFFICIAL_IMAGES["diff_ecp"],
    },
    {
        "title": "Student Advisory (SAP)",
        "grades": "Grades VI – VIII",
        "summary": "Guided self-discovery helping middle-schoolers build confidence before major life choices.",
        "photo": OFFICIAL_IMAGES["diff_sap"],
    },
    {
        "title": "Shri Reading Programme",
        "grades": "Junior & Primary",
        "summary": "Storytelling & role-play building strong readers, active listeners & confident speakers.",
        "photo": OFFICIAL_IMAGES["diff_reading"],
    },
]

SIGNATURE_PROGRAMMES: list[dict[str, str]] = [
    {
        "title": "Shri Sparsh",
        "badge": "Inclusion & Counselling",
        "summary": "Tailored learning & counselling support celebrating neurodiversity, special needs, and gifted learners.",
        "photo": OFFICIAL_IMAGES["prog_sparsh"],
    },
    {
        "title": "Shri Paryavaran",
        "badge": "Planet Stewardship",
        "summary": "Student-led tree plantations, E-waste collection, cleanliness drives & eco-friendly festival campaigns.",
        "photo": OFFICIAL_IMAGES["prog_paryavaran"],
    },
    {
        "title": "Shri Dayitv & Interact Club",
        "badge": "Rotary District 3150",
        "summary": "Community fundraising, plastic-free & zero-food-waste campaigns, plus first-aid & Rotary leadership.",
        "photo": OFFICIAL_IMAGES["prog_dayitv"],
    },
]

FACILITIES_GALLERY: list[dict[str, str]] = [
    {
        "title": "Thinking Arcade",
        "subtitle": "Critical thinking & creative exploration hub",
        "photo": OFFICIAL_IMAGES["thinking_arcade"],
    },
    {
        "title": "4.5-Acre Sports Spaces",
        "subtitle": "Soccer, cricket, basketball, skating, yoga & taekwondo",
        "photo": OFFICIAL_IMAGES["sports_facilities"],
    },
    {
        "title": "STEAM & Science Labs",
        "subtitle": "Tinkering, Robotics with Embedded AI & hands-on labs",
        "photo": OFFICIAL_IMAGES["steam_lab"],
    },
    {
        "title": "Learning Dens",
        "subtitle": "Junior & Senior Libraries in English, Hindi & Telugu",
        "photo": OFFICIAL_IMAGES["learning_dens"],
    },
    {
        "title": "Wonder & Play Zones",
        "subtitle": "Play gym, sand pit, vegetable & texture gardens",
        "photo": OFFICIAL_IMAGES["wonder_spaces"],
    },
    {
        "title": "Music, Dance & Hall",
        "subtitle": "Curated music room, 2 dance studios & dining hall",
        "photo": OFFICIAL_IMAGES["music_room"],
    },
]

SIGNATURE_EVENTS: list[dict[str, str]] = [
    {
        "title": "Form Evenings & Mornings",
        "subtitle": "100% student participation in annual cultural showcases.",
        "photo": OFFICIAL_IMAGES["event_form_evening"],
    },
    {
        "title": "Shri Khel",
        "subtitle": "Segment-wise Annual Sports Day across 4 Houses.",
        "photo": OFFICIAL_IMAGES["event_shri_khel"],
    },
    {
        "title": "The 'All About' Series",
        "subtitle": "School-wide themed mini-museums & interdisciplinary showcases.",
        "photo": OFFICIAL_IMAGES["event_all_about"],
    },
    {
        "title": "Shri Colloquium (MUN)",
        "subtitle": "SDG-anchored Model United Nations diplomacy & debate.",
        "photo": OFFICIAL_IMAGES["event_colloquium"],
    },
    {
        "title": "TED-Ed Student Club",
        "subtitle": "5+ years · Grades V–XI · 150+ student talks published.",
        "photo": OFFICIAL_IMAGES["event_ted_ed"],
    },
    {
        "title": "Shri Utsav & Kalamanch",
        "subtitle": "City-wide inter-school fest & annual integrated art exhibition.",
        "photo": OFFICIAL_IMAGES["event_kalamanch"],
    },
]

LEADERSHIP_LIST: list[dict[str, str]] = [
    {
        "id": "sindhura",
        "name": "Ms. Sindhura Indukuri",
        "role": "Managing Director & Founder",
        "dept": "Executive Leadership",
        "tier": "founders",
        "photo": OFFICIAL_IMAGES["portrait_sindhura"],
        "short_bio": "BITS Pilani & Babson MBA alumna; co-founded TSUS Hyderabad in 2017 and scaled it to 2,100+ students.",
        "bio": "Co-founder & MD of The Shri Ram Hyderabad Schools. Alumna of BITS Pilani and Babson F.W. Olin Graduate School of Business (MBA). Passionate about value-driven education, she established TSUS Hyderabad in 2017 and led its growth into a premier CBSE K–12 institution of 2,100+ students.",
    },
    {
        "id": "aishwarya",
        "name": "Ms. Aishwarya Kurra",
        "role": "Managing Director & Founder",
        "dept": "Executive Leadership",
        "tier": "founders",
        "photo": OFFICIAL_IMAGES["portrait_aishwarya"],
        "short_bio": "Harvard GSD, Oxford MBM & JNSPA architect-educator; Bharat Gaurav Awardee designing joyful spaces.",
        "bio": "Visionary designer-educator with a design certification from Harvard Graduate School of Design, B.Arch (JNSPA), and MBM from Oxford University, UK. Recipient of the Bharat Gaurav Award, she champions inspiring spaces and 360-degree holistic learning.",
    },
    {
        "id": "jyothi",
        "name": "Rtn. Dr. Jyothi Reddy Ghanta",
        "role": "Director Org. Development & Founder Principal",
        "dept": "Executive Leadership",
        "tier": "founders",
        "photo": OFFICIAL_IMAGES["portrait_jyothi"],
        "short_bio": "20+ yrs educator, NLP coach & Rotary leader; Dr. APJ Abdul Kalam Award & Climate Action Ambassador.",
        "bio": "Founding Principal of TSUS Hyderabad and Director Education of The Shri Ram Hyderabad Schools with 20+ years in education. Holds an Honorary Doctorate, NLP & Leadership Coach credentials, and honours including the Dr. A.P.J. Abdul Kalam Director's Award and Climate Action Ambassador Award.",
    },
    {
        "id": "usha",
        "name": "Ms. Usha Ramaswamy",
        "role": "Vice Principal, Senior School",
        "dept": "Academic Leadership",
        "tier": "academics",
        "photo": OFFICIAL_IMAGES["portrait_usha"],
        "short_bio": "25+ yrs (15 yrs at TSRS Aravali); Delhi Univ. MA/LLB/B.Ed. & IIM Calcutta Leadership.",
        "bio": "25+ years in education, including 15 years at The Shri Ram School Aravali. Holds MA English, LLB, B.Ed. (Delhi University), CS, and Education Leadership Certificate from IIM Calcutta. Calls herself the school's Chief Experience Officer.",
    },
    {
        "id": "nirupama",
        "name": "Ms. Nirupama Katikaneni",
        "role": "Vice Principal, Junior School",
        "dept": "Academic Leadership",
        "tier": "academics",
        "photo": OFFICIAL_IMAGES["portrait_nirupama"],
        "short_bio": "24 yrs in education; M.Com & NLP Practitioner championing joyful child-centric Junior School.",
        "bio": "Accomplished educator with 24 years of experience who grew from Grade IV teacher to Junior School Vice Principal at TSUS. M.Com & NLP Practitioner dedicated to innovative pedagogy, inclusivity, and parent partnerships.",
    },
    {
        "id": "shweta",
        "name": "Ms. Shweta Vaze",
        "role": "Academic Head (Grades VI to XII)",
        "dept": "Academic Leadership",
        "tier": "academics",
        "photo": OFFICIAL_IMAGES["portrait_shweta"],
        "short_bio": "15+ yrs Senior Math educator; Gold Medallist MCA, Six Sigma Green Belt & CENTA National Ranker.",
        "bio": "15+ years teaching Senior Secondary Mathematics & school administration. Gold Medallist MCA, B.Sc Math (Hons), B.Ed., Six Sigma Green Belt, CENTA TPO National Rank Holder & CBSE Sahodaya Inspiring Teacher Awardee.",
    },
    {
        "id": "sandhya",
        "name": "Ms. Sandhya Mallareddy",
        "role": "Head Curriculum & Pedagogy",
        "dept": "Primary School",
        "tier": "academics",
        "photo": OFFICIAL_IMAGES["portrait_sandhya"],
        "short_bio": "14+ yrs educator; Azim Premji Univ. ECCE, Special Needs Diploma & mindfulness mentor.",
        "bio": "14+ years in holistic education with an MBA, B.Ed., PG Diploma in Teaching Children with Learning Disabilities, ECCE Diploma from Azim Premji University, and Art of Living mindfulness teaching.",
    },
    {
        "id": "pushpa",
        "name": "Ms. Pushpa Upadhyaya",
        "role": "Head Student Welfare Advisory",
        "dept": "Student Wellbeing",
        "tier": "academics",
        "photo": OFFICIAL_IMAGES["portrait_pushpa"],
        "short_bio": "14 yrs across CBSE & Cambridge; MA English, M.Ed., IIM Ahmedabad Mindfulness alumna.",
        "bio": "14 years of teaching across State, CBSE, and Cambridge curricula. MA English, M.Ed., APSET, CTET, trained in Mindfulness & Social Intelligence at IIM Ahmedabad, championing student voice and emotional wellbeing.",
    },
    {
        "id": "nisha",
        "name": "Ms. Nisha Chander",
        "role": "Vice President, Operations & HR",
        "dept": "Operations & Culture",
        "tier": "admin",
        "photo": OFFICIAL_IMAGES["portrait_nisha"],
        "short_bio": "20+ yrs operations & HR leader; XLRI Jamshedpur & ICFAI alumna leading #LookUp & Evaraa.",
        "bio": "20+ years in finance, operations & people leadership. Alumna of XLRI Jamshedpur (Transformational Leadership) and ICFAI Business School. Drives Great Place To Work culture, educator wellbeing, and the Evaraa Card programme.",
    },
    {
        "id": "sarath",
        "name": "Mr. Sarath Chandra Immadisetty",
        "role": "Bursar",
        "dept": "Campus Administration",
        "tier": "admin",
        "photo": OFFICIAL_IMAGES["portrait_sarath"],
        "short_bio": "20+ yrs school administration; MBA from Auckland University, New Zealand.",
        "bio": "Over 20 years of experience in school administration and campus operations, holding an MBA in General Management from Auckland University, New Zealand. Ensures smooth systems, safety, and operational excellence.",
    },
]

ORG_CHART_TIERS: list[dict[str, Any]] = [
    {
        "id": "tier_founders",
        "level": 1,
        "category": "founders",
        "title": "Founders & Executive Leadership",
        "subtitle": "Vision, Shri Philosophy & Institutional Direction",
        "accent": "teal",
        "members": [
            {
                "name": m["name"],
                "role": m["role"],
                "dept": m["dept"],
                "photo": m["photo"],
                "note": m["short_bio"],
                "query": f"Tell me about {m['name']}",
            }
            for m in LEADERSHIP_LIST
            if m["tier"] == "founders"
        ],
    },
    {
        "id": "tier_academics",
        "level": 2,
        "category": "academics",
        "title": "Academic & Student Welfare Leadership",
        "subtitle": "Vice Principals, Curriculum & Wellbeing Heads",
        "accent": "gold",
        "members": [
            {
                "name": m["name"],
                "role": m["role"],
                "dept": m["dept"],
                "photo": m["photo"],
                "note": m["short_bio"],
                "query": f"Tell me about {m['name']}",
            }
            for m in LEADERSHIP_LIST
            if m["tier"] == "academics"
        ],
    },
    {
        "id": "tier_admin",
        "level": 3,
        "category": "admin",
        "title": "Operations, HR & Campus Administration",
        "subtitle": "Great Place To Work Culture, Safety & Infrastructure",
        "accent": "slate",
        "members": [
            {
                "name": m["name"],
                "role": m["role"],
                "dept": m["dept"],
                "photo": m["photo"],
                "note": m["short_bio"],
                "query": f"Tell me about {m['name']}",
            }
            for m in LEADERSHIP_LIST
            if m["tier"] == "admin"
        ],
    },
]

ADMISSION_GRADES: list[str] = [
    "Nav Kadam (Nursery)",
    "Pyaare Kadam (PP1 · 4 yrs)",
    "Badhte Kadam (PP2 · 5 yrs)",
    "Grade 1 (6 yrs)",
    "Grade 2",
    "Grade 3",
    "Grade 4",
    "Grade 5",
    "Grade 6",
    "Grade 7",
    "Grade 8",
    "Grade 9",
    "Grade 10",
    "Grade 11 (Science / Commerce / Humanities)",
    "Grade 12",
]

ADMISSIONS_DOCUMENTS: list[str] = [
    "Self-certified copy of Municipal Birth Certificate",
    "6 passport photos of child + 2 of each parent",
    "Proof of Residence (Aadhaar / Passport / Lease / Utility Bill)",
    "Self-certified Aadhaar Card copies of child & parents",
    "Immunization / Vaccination chart copy",
    "Previous school Report Card & Original TC (Grade II & above)",
]

FAQS: list[dict[str, str]] = [
    {
        "topic": "Admissions",
        "q": "What is the age criteria for Pre-Primary & Grade 1?",
        "a": "As on 30 June of the admission year: **Pyaare Kadam (PP1)** is 4 years, **Badhte Kadam (PP2)** is 5 years, and **Grade 1** is 6 years. Admissions follow a transparent first-come, first-served basis.",
    },
    {
        "topic": "Admissions",
        "q": "Do you accept students from ICSE, IB, Cambridge, or State boards?",
        "a": "Yes! TSUS Hyderabad welcomes transfers from ICSE, State Board, IB, and Cambridge schools subject to CBSE norms.",
    },
    {
        "topic": "Admissions",
        "q": "Is there sibling preference for admissions?",
        "a": "Yes — eligible siblings of current TSUS students are automatically placed at the top of their respective waiting-list category.",
    },
    {
        "topic": "Academics",
        "q": "What curriculum and pedagogy does TSUS follow?",
        "a": "TSUS blends the **CBSE curriculum** with the time-tested **'Shri Way'** — progressive, child-centred, experiential learning fully aligned with **NEP 2020** (PK to Grade XII).",
    },
    {
        "topic": "Academics",
        "q": "What is the teacher–student ratio?",
        "a": "We maintain a **1:11 whole-school teacher–student ratio**, plus one dedicated *didi* per section in Pre-Primary.",
    },
    {
        "topic": "Academics",
        "q": "When do formal exams begin?",
        "a": "Junior School uses stress-free continuous evaluation (Understanding, Application & Effort). Formal formative & summative assessments begin in **Middle School** (cycle tests, projects, presentations, Ei CARES & CBSE pattern).",
    },
    {
        "topic": "Campus & Timings",
        "q": "Where is TSUS Hyderabad located and what are the school timings?",
        "a": "Located at **Financial District, Nanakramguda, Gachibowli (Hyderabad – 500032)**. Timings for PK–BK and Grades I–XI are **8:20 AM to 3:10 PM**. Saturdays are off for NK–Gr VII; alternate Saturdays working for Gr VIII–XI.",
    },
    {
        "topic": "Campus & Timings",
        "q": "What is the House System at TSUS?",
        "a": "Every Shriite joins one of four vibrant houses: **Abhay** (Red), **Lakshya** (Green), **Dhairya** (Blue), and **Nishchay** (Yellow).",
    },
    {
        "topic": "Safety & Transport",
        "q": "Do you offer AC school bus transport with tracking?",
        "a": "Yes — a fleet of **air-conditioned school buses** covers major Hyderabad areas with **CCTV surveillance** and **live GPS bus tracking**.",
    },
    {
        "topic": "Safety & Transport",
        "q": "What medical, safety & hygiene protocols are in place?",
        "a": "On-campus infirmary with **2 full-time nurses**, **on-campus ambulance**, tie-ups with **KIMS & Rainbow Hospitals**, staff background checks, mandatory **POSH/POCSO** training, daily evening fumigation & twice-weekly deep cleaning.",
    },
    {
        "topic": "Safety & Transport",
        "q": "Does TSUS provide meals and what is the birthday policy?",
        "a": "We offer an optional **nutritionist-curated breakfast, lunch & snack** programme. Campus follows a healthy **no-sweets birthday policy** (dry fruits or *chikkis* only).",
    },
    {
        "topic": "Campus & Timings",
        "q": "How do parents stay updated on classroom learning?",
        "a": "Through the **Shri Connect** portal (daily updates & homework), term **Shri Bulletins**, SMS/email, twice-yearly report cards, and scheduled or walk-in PTMs.",
    },
]

TESTIMONIALS: list[dict[str, str]] = [
    {
        "name": "Shilpa Chintalapati",
        "role": "Parent of 7 & 13 yr old Shriites",
        "quote": "TSUS is home away from home — deep integrity, values, and pursuit of excellence while nurturing each child's individuality.",
    },
    {
        "name": "Mrs. Gowri Ravi",
        "role": "Parent (Transferred from Gurgaon IB School)",
        "quote": "We found the exact thinker profile, warmth, and values we hoped for, inspired deeply by Dr. Jyothi Reddy and her team.",
    },
    {
        "name": "Mr. Vinay Agarwal",
        "role": "Parent",
        "quote": "Wonderful balance of academics, sports, liberal arts, social responsibility, weekly parent reports, and strong campus safety.",
    },
    {
        "name": "Rimjhim Thapar",
        "role": "Shriite",
        "quote": "My teachers have been mentors and friends have been family — the Shri values and differentiators shaped who I am today.",
    },
]

DEFAULT_VIDEOS: list[dict[str, str]] = [
    {"id": "1GNAuNJ0Kk0", "title": "Life at The Shri Ram Universal School, Hyderabad", "url": "https://www.youtube.com/watch?v=1GNAuNJ0Kk0"},
    {"id": "3Jd92h5dARc", "title": "Happy School — Shri Way of Learning", "url": "https://www.youtube.com/watch?v=3Jd92h5dARc"},
    {"id": "CH5GGBJBin0", "title": "Senior Secondary & Student Voices", "url": "https://www.youtube.com/watch?v=CH5GGBJBin0"},
    {"id": "G3F4KuU-Tvo", "title": "Shri Signature Events & Celebrations", "url": "https://www.youtube.com/watch?v=G3F4KuU-Tvo"},
]


def next_5am_ist(now_ist: datetime | None = None) -> datetime:
    cur = now_ist or datetime.now(IST)
    target = cur.replace(hour=5, minute=0, second=0, microsecond=0)
    if target <= cur:
        target += timedelta(days=1)
    return target


def is_tinyfish_configured(api_key: str | None = None) -> bool:
    return bool((api_key or os.getenv("TINYFISH_API_KEY") or "").strip())


def is_fee_related_text(text: str) -> bool:
    t = (text or "").lower()
    return bool(re.search(r"\b(fee|fees|tuition|instalment|installment|fee structure|annual cost|term fee)\b", t))


async def tinyfish_search_and_fetch(
    query: str,
    api_key: str,
    limit: int = 4,
    fetch_top: int = 1,
) -> list[dict[str, str]]:
    if not api_key:
        return []
    hits: list[dict[str, str]] = []
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                TINYFISH_SEARCH_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"query": f"site:tsushyderabad.com {query}", "limit": limit},
            )
            if res.status_code == 200:
                items = res.json().get("results") or []
                for it in items[:limit]:
                    url = str(it.get("url") or "")
                    if "tsushyderabad.com" not in url:
                        continue
                    hits.append({
                        "title": str(it.get("title") or "tsushyderabad.com"),
                        "body": str(it.get("snippet") or it.get("content") or ""),
                        "url": url,
                        "badge": "Live tsushyderabad.com",
                    })
    except Exception as exc:
        logger.debug("TinyFish search skipped: %s", exc)
    return hits


def send_enquiry_email_if_configured(enquiry: dict[str, Any]) -> bool:
    host = os.getenv("SMTP_HOST", "").strip()
    user = os.getenv("SMTP_USER", "").strip()
    pwd = os.getenv("SMTP_PASS", "").strip()
    to_addr = os.getenv("ADMISSIONS_EMAIL_TO", CONTACTS["email"]).strip()
    if not (host and user and pwd):
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = f"[TSUS Concierge] New School Tour Enquiry — {enquiry.get('ref', '')}"
        msg["From"] = user
        msg["To"] = to_addr
        msg.set_content(json.dumps(enquiry, indent=2, ensure_ascii=False))
        port = int(os.getenv("SMTP_PORT", "587"))
        with smtplib.SMTP(host, port, timeout=10) as smtp:
            smtp.starttls()
            smtp.login(user, pwd)
            smtp.send_message(msg)
        return True
    except Exception as exc:
        logger.warning("SMTP enquiry email failed: %s", exc)
        return False


class TsusKnowledgeBase:
    """In-memory structured Knowledge Repository synced with tsus_snapshot.json."""

    def __init__(self) -> None:
        self.contacts = CONTACTS
        self.stages = LEARNING_STAGES
        self.streams = SENIOR_STREAMS
        self.differentiators = SHRI_DIFFERENTIATORS
        self.signature_programmes = SIGNATURE_PROGRAMMES
        self.facilities = FACILITIES_GALLERY
        self.events = SIGNATURE_EVENTS
        self.leadership = LEADERSHIP_LIST
        self.faqs = FAQS
        self.testimonials = TESTIMONIALS
        self.videos: list[dict[str, str]] = list(DEFAULT_VIDEOS)
        self.pages: list[dict[str, str]] = []
        self.synced_at: str = datetime.now(timezone.utc).isoformat()
        self.images_count: int = len(OFFICIAL_IMAGES)

    def load_snapshot_if_present(self) -> None:
        for path in (SNAPSHOT_PATH, KB_JSON_PATH):
            if path.exists():
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    self.synced_at = data.get("synced_at") or self.synced_at
                    self.pages = data.get("pages") or []
                    self.images_count = int(data.get("images_count") or len(OFFICIAL_IMAGES))
                    if data.get("videos"):
                        self.videos = data["videos"]
                    logger.info(
                        "Loaded TSUS Knowledge Snapshot (%d pages, %d videos, %d images)",
                        len(self.pages),
                        len(self.videos),
                        self.images_count,
                    )
                    return
                except Exception as exc:
                    logger.warning("Failed loading snapshot %s: %s", path, exc)

    async def ensure_master_data_ready(self) -> None:
        if not self.pages:
            self.load_snapshot_if_present()

    async def ensure_fresh(self, force: bool = False) -> dict[str, Any]:
        if force:
            self.synced_at = datetime.now(timezone.utc).isoformat()
        return self.stats()

    def stats(self) -> dict[str, Any]:
        return {
            "synced_at": self.synced_at,
            "pages_indexed": len(self.pages),
            "faqs_count": len(self.faqs),
            "images_count": self.images_count,
            "leadership_count": len(self.leadership),
            "videos_count": len(self.videos),
        }

    def search_knowledge(self, query: str, limit: int = 5) -> list[dict[str, str]]:
        tokens = [w for w in re.findall(r"[a-z0-9]+", (query or "").lower()) if len(w) >= 3]
        if not tokens:
            return []
        scored: list[tuple[int, dict[str, str]]] = []

        for faq in self.faqs:
            hay = f"{faq['topic']} {faq['q']} {faq['a']}".lower()
            score = sum(3 if t in faq["q"].lower() else (1 if t in hay else 0) for t in tokens)
            if score > 0:
                scored.append((score + 2, {"title": faq["q"], "body": faq["a"], "badge": f"FAQ · {faq['topic']}"}))

        for ldr in self.leadership:
            hay = f"{ldr['name']} {ldr['role']} {ldr['bio']}".lower()
            score = sum(4 if t in ldr["name"].lower() else (1 if t in hay else 0) for t in tokens)
            if score > 0:
                scored.append((score + 1, {"title": f"{ldr['name']} — {ldr['role']}", "body": ldr["bio"], "badge": "Leadership"}))

        for page in self.pages:
            title = page.get("title", "")
            snippet = page.get("snippet", "")
            hay = f"{title} {snippet}".lower()
            score = sum(3 if t in title.lower() else (1 if t in hay else 0) for t in tokens)
            if score > 0:
                scored.append((score, {"title": title or "TSUS Hyderabad", "body": snippet[:450], "badge": "tsushyderabad.com"}))

        scored.sort(key=lambda x: -x[0])
        return [item for _, item in scored[:limit]]


kb = TsusKnowledgeBase()
