"""Department-Wise, Org Structure & Programme Knowledge Graph for TSUS Hyderabad."""

from __future__ import annotations

from typing import Any

# Node Groups (Departments & Domains) with distinct Obsidian-inspired neon/jewel hues
GRAPH_GROUPS: list[dict[str, str]] = [
    {"id": "core", "label": "School Hub & Philosophy", "color": "#2dd4bf", "folder": "00_Core"},
    {"id": "org", "label": "Org Structure & Leadership", "color": "#38bdf8", "folder": "01_Org_Structure"},
    {"id": "academics", "label": "Academic Wings (PK–XII)", "color": "#818cf8", "folder": "02_Academics"},
    {"id": "differentiators", "label": "Shri Differentiators", "color": "#c084fc", "folder": "03_Differentiators"},
    {"id": "campus", "label": "Campus & Facilities", "color": "#34d399", "folder": "04_Campus_Facilities"},
    {"id": "events_sports", "label": "Events, Houses & Sports", "color": "#fbbf24", "folder": "05_Events_Sports"},
    {"id": "careers_alumni", "label": "Career Cell & Alumni", "color": "#fb7185", "folder": "06_Careers_Alumni"},
    {"id": "admissions_awards", "label": "Admissions, Safety & Awards", "color": "#f97316", "folder": "07_Admissions_Awards"},
]

# Edge Types matching the Obsidian Code-Graph legend aesthetic
GRAPH_EDGE_TYPES: list[dict[str, str]] = [
    {"id": "leads", "label": "Leads / Reports To", "color": "#38bdf8"},
    {"id": "delivers", "label": "Delivers / Teaches", "color": "#818cf8"},
    {"id": "includes", "label": "Includes Programme", "color": "#c084fc"},
    {"id": "hosted_at", "label": "Hosted At / Uses Space", "color": "#34d399"},
    {"id": "partners", "label": "Partners / Pathways", "color": "#fb7185"},
    {"id": "awarded", "label": "Recognised / Ranked", "color": "#fbbf24"},
    {"id": "supports", "label": "Supports / Policy", "color": "#f97316"},
]

GRAPH_NODES: list[dict[str, Any]] = [
    # 00 Core Hub & Philosophy
    {"id": "tsus_hub", "label": "TSUS Hyderabad", "group": "core", "tier": "Hub", "size": 22, "summary": "The Shri Ram Universal School, Hyderabad (Est. 2017 · CBSE · 2,100+ Shriites · #HappySchool).", "query": "Tell me about TSUS and 1-4-20"},
    {"id": "story_1420", "label": "Story of 1-4-20", "group": "core", "tier": "Philosophy", "size": 14, "summary": "1 Purpose, 4 Core Values (Integrity, Pursuit of Excellence, Sensitivity, Pride in Heritage) & 20 Launch Pads.", "query": "Tell me about TSUS and 1-4-20"},
    {"id": "shri_educare", "label": "Shri Educare (SEL)", "group": "core", "tier": "Partner", "size": 13, "summary": "Educational partner bringing The Shri Ram School Delhi/Gurgaon 'Shri Way' pedagogy to Hyderabad.", "query": "Tell me about TSUS and 1-4-20"},
    {"id": "three_way", "label": "Three-Way Handshake", "group": "core", "tier": "Culture", "size": 11, "summary": "Equal partnership between Child, Parent & Shri Educator via Shri Connect & Shri Samvad.", "query": "About TSUS philosophy"},

    # 01 Org Structure & Leadership (10 Verified Leaders + 3 Dept Hubs)
    {"id": "dept_exec", "label": "Executive Leadership", "group": "org", "tier": "Tier 1", "size": 16, "summary": "Founders & Managing Directors + Director Org Development & Founder Principal.", "query": "Show leadership org chart"},
    {"id": "dept_acad_lead", "label": "Academic Leadership", "group": "org", "tier": "Tier 2", "size": 15, "summary": "Senior & Junior Vice Principals, Academic Head, Curriculum & Student Welfare Heads.", "query": "Show leadership org chart"},
    {"id": "dept_ops", "label": "Operations & HR Dept", "group": "org", "tier": "Tier 3", "size": 14, "summary": "Great Place To Work® HR, #LookUp culture, Campus Safety, Infrastructure & Bursar.", "query": "Show leadership org chart"},

    {"id": "ldr_sindhura", "label": "Ms. Sindhura Indukuri", "group": "org", "tier": "MD & Founder", "size": 13, "summary": "Managing Director & Founder · BITS Pilani & Babson MBA · Scaled TSUS to 2,100+ students.", "query": "Tell me about Ms. Sindhura Indukuri"},
    {"id": "ldr_aishwarya", "label": "Ms. Aishwarya Kurra", "group": "org", "tier": "MD & Founder", "size": 13, "summary": "Managing Director & Founder · Harvard GSD & Oxford MBM · Bharat Gaurav Awardee.", "query": "Tell me about Ms. Aishwarya Kurra"},
    {"id": "ldr_jyothi", "label": "Rtn. Dr. Jyothi Reddy", "group": "org", "tier": "Founder Principal", "size": 14, "summary": "Director Org. Development & Founder Principal · Dr. APJ Abdul Kalam Award & Rotary Leader.", "query": "Tell me about Dr. Jyothi Reddy"},
    {"id": "ldr_usha", "label": "Ms. Usha Ramaswamy", "group": "org", "tier": "VP Senior School", "size": 11, "summary": "Vice Principal, Senior School · 25+ yrs (15 yrs TSRS Aravali) · IIM Calcutta Leadership.", "query": "Tell me about Ms. Usha Ramaswamy"},
    {"id": "ldr_nirupama", "label": "Ms. Nirupama Katikaneni", "group": "org", "tier": "VP Junior School", "size": 11, "summary": "Vice Principal, Junior School · 24 yrs in education · NLP Practitioner.", "query": "Tell me about Ms. Nirupama Katikaneni"},
    {"id": "ldr_shweta", "label": "Ms. Shweta Vaze", "group": "org", "tier": "Academic Head VI–XII", "size": 10, "summary": "Academic Head (Grades VI–XII) · Gold Medallist MCA · CENTA National Ranker.", "query": "Tell me about Ms. Shweta Vaze"},
    {"id": "ldr_sandhya", "label": "Ms. Sandhya Mallareddy", "group": "org", "tier": "Head Curriculum", "size": 10, "summary": "Head Curriculum & Pedagogy (Primary) · Azim Premji Univ. ECCE & Special Needs Diploma.", "query": "Tell me about Ms. Sandhya Mallareddy"},
    {"id": "ldr_pushpa", "label": "Ms. Pushpa Upadhyaya", "group": "org", "tier": "Head Student Welfare", "size": 10, "summary": "Head Student Welfare Advisory · IIM Ahmedabad Mindfulness & Social Intelligence.", "query": "Tell me about Ms. Pushpa Upadhyaya"},
    {"id": "ldr_nisha", "label": "Ms. Nisha Chander", "group": "org", "tier": "VP Operations & HR", "size": 11, "summary": "VP Operations & HR · XLRI Jamshedpur · Leads #LookUp culture & Evaraa Card.", "query": "Tell me about Ms. Nisha Chander"},
    {"id": "ldr_sarath", "label": "Mr. Sarath Chandra", "group": "org", "tier": "Bursar", "size": 10, "summary": "Bursar · MBA Auckland University (NZ) · 20+ yrs campus administration & safety.", "query": "Tell me about Mr. Sarath Chandra"},

    # 02 Academic Wings & Streams
    {"id": "dept_academics", "label": "Academics (CBSE + Shri)", "group": "academics", "tier": "Department", "size": 17, "summary": "NEP 2020-aligned CBSE curriculum + The Shri Way across 5 stages (PK–Grade XII), 1:11 ratio.", "query": "Show academics PK to Grade 12"},
    {"id": "stage_elem", "label": "Elementary (PK–Gr II)", "group": "academics", "tier": "Wing", "size": 12, "summary": "NK, Pyaare Kadam (PP1), Badhte Kadam (PP2), Gr I–II · Play-based + 1 didi per section.", "query": "Tell me about Elementary School"},
    {"id": "stage_prim", "label": "Primary (Gr III–V)", "group": "academics", "tier": "Wing", "size": 12, "summary": "Experiential learning, Research & Referral, Writer's Workshop & Shri Reading Programme.", "query": "Tell me about Primary School"},
    {"id": "stage_mid", "label": "Middle (Gr VI–VIII)", "group": "academics", "tier": "Wing", "size": 12, "summary": "Robotics with Embedded AI, Ei CARES, SAP & French/Spanish/Hindi/Telugu languages.", "query": "Tell me about Middle School"},
    {"id": "stage_sec", "label": "Secondary (Gr IX–X)", "group": "academics", "tier": "Wing", "size": 12, "summary": "CBSE Board readiness, inquiry projects, Career Cell & community leadership.", "query": "Tell me about Secondary School"},
    {"id": "stage_srsec", "label": "Senior Secondary (XI–XII)", "group": "academics", "tier": "Wing", "size": 15, "summary": "Science, Commerce & Humanities streams + 10 Senior Shri Differentiators.", "query": "Senior secondary streams Science Commerce Humanities"},
    {"id": "stream_sci", "label": "Science Stream", "group": "academics", "tier": "Stream", "size": 10, "summary": "Physics, Chemistry + Math/Bio/Entrepreneurship + IP (Python/SQL)/Economics/Psychology/Legal.", "query": "Senior secondary streams"},
    {"id": "stream_com", "label": "Commerce Stream", "group": "academics", "tier": "Stream", "size": 10, "summary": "Business Studies, Accountancy + Applied Math/Math/Entrepreneurship + Economics/Legal/IP.", "query": "Senior secondary streams"},
    {"id": "stream_hum", "label": "Humanities Stream", "group": "academics", "tier": "Stream", "size": 10, "summary": "Psychology, Political Science + Applied Math/Entrepreneurship + Legal Studies/Economics.", "query": "Senior secondary streams"},

    # 03 Shri Differentiators & Student Signature Programmes
    {"id": "dept_diff", "label": "Shri Differentiators", "group": "differentiators", "tier": "Department", "size": 16, "summary": "7 Core Differentiators + 3 Student Signature Programmes + 10 Senior Differentiators.", "query": "Tell me about Shri Differentiators and Shri Sparsh"},
    {"id": "diff_wonder", "label": "Wonder Time", "group": "differentiators", "tier": "Elementary", "size": 10, "summary": "Sensory discovery studio where young learners observe, experiment & form inferences.", "query": "Tell me about Wonder Time"},
    {"id": "diff_rr", "label": "Research & Referral", "group": "differentiators", "tier": "Primary/Middle", "size": 10, "summary": "360-degree cross-disciplinary research across literature, people, performing & visual arts.", "query": "Tell me about Shri Differentiators"},
    {"id": "diff_writers", "label": "Writer's Workshop", "group": "differentiators", "tier": "Gr IV–V", "size": 10, "summary": "Draft-to-publication creative writing integrated into English for Grades IV & V.", "query": "Tell me about Shri Differentiators"},
    {"id": "diff_sap", "label": "Student Advisory (SAP)", "group": "differentiators", "tier": "Gr VI–VIII", "size": 10, "summary": "Guided self-discovery & resilience building for Middle School students.", "query": "Tell me about Shri Differentiators"},
    {"id": "diff_ecp", "label": "ECP & Shri Paryavaran", "group": "differentiators", "tier": "Sustainability", "size": 11, "summary": "Environment Consciousness Programme, tree planting, E-waste & eco-festival drives.", "query": "Tell me about Shri Differentiators"},
    {"id": "prog_sparsh", "label": "Shri Sparsh", "group": "differentiators", "tier": "Inclusion", "size": 11, "summary": "Inclusive learning & counselling supporting neurodiversity, special needs & gifted learners.", "query": "Tell me about Shri Sparsh"},
    {"id": "prog_dayitv", "label": "Shri Dayitv & Interact", "group": "differentiators", "tier": "Service", "size": 11, "summary": "Community outreach, Shri Dil Se & Rotary Club of Jubilee Hills Interact Club (RI Dist. 3150).", "query": "Tell me about Shri Differentiators"},
    {"id": "prog_bizdom", "label": "Shri Bizdom & Innoway", "group": "differentiators", "tier": "Senior", "size": 10, "summary": "Entrepreneurship & Design Thinking cells + Shri Fin Q, Shri North Star & Scholaris Grant.", "query": "Senior secondary streams"},

    # 04 Campus & Facilities
    {"id": "dept_campus", "label": "Campus & Facilities", "group": "campus", "tier": "Department", "size": 16, "summary": "Verdant Financial District campus (Nanakramguda, Gachibowli) with 4.5-acre open sports spaces.", "query": "Show campus facilities and Thinking Arcade"},
    {"id": "fac_arcade", "label": "Thinking Arcade", "group": "campus", "tier": "Learning Space", "size": 10, "summary": "Curated critical thinking & creativity zone for experiential discovery.", "query": "Show campus facilities"},
    {"id": "fac_wonder", "label": "Wonder & Play Zones", "group": "campus", "tier": "Learning Space", "size": 10, "summary": "Wonder Time studio, role-play room, play gym, sand pit, vegetable & texture gardens.", "query": "Show campus facilities"},
    {"id": "fac_dens", "label": "Learning Dens (Libraries)", "group": "campus", "tier": "Library", "size": 10, "summary": "Junior & Senior Libraries with eclectic collections in English, Hindi & Telugu.", "query": "Show campus facilities"},
    {"id": "fac_steam", "label": "STEAM & Science Labs", "group": "campus", "tier": "Labs", "size": 11, "summary": "Cogno tinkering lab (Robotics & AI), Physics/Chem/Bio labs & 2 Computer Labs.", "query": "Show campus facilities"},
    {"id": "fac_arts", "label": "Music, Dance & Hall", "group": "campus", "tier": "Arts", "size": 10, "summary": "Music studio, 2 classical/contemporary dance studios & Multipurpose Hall/Cafeteria.", "query": "Show campus facilities"},
    {"id": "fac_sports", "label": "4.5-Acre Sports Grounds", "group": "campus", "tier": "Sports", "size": 12, "summary": "Soccer, cricket, basketball, skating, yoga, taekwondo, athletics & handball arenas.", "query": "Show events and sports"},

    # 05 Events, Houses & Sports
    {"id": "dept_events", "label": "Signature Events & Sports", "group": "events_sports", "tier": "Department", "size": 15, "summary": "11 Signature Events ensuring 100% student stage participation + 4-House System.", "query": "Show signature events and sports"},
    {"id": "ev_houses", "label": "4 Houses (Abhay·Lakshya·Dhairya·Nishchay)", "group": "events_sports", "tier": "Culture", "size": 11, "summary": "Abhay (Red), Lakshya (Green), Dhairya (Blue), Nishchay (Yellow).", "query": "What is the house system?"},
    {"id": "ev_khel", "label": "Shri Khel & Run for Fun", "group": "events_sports", "tier": "Sports", "size": 10, "summary": "Segment-wise Annual Sports Day (100% participation) & Elementary Run for Fun.", "query": "Show signature events and sports"},
    {"id": "ev_utsav", "label": "Shri Utsav & Form Evenings", "group": "events_sports", "tier": "Cultural", "size": 10, "summary": "Annual inter-school extravaganza, Form Mornings/Evenings & Shri Kalamanch Art Show.", "query": "Show signature events and sports"},
    {"id": "ev_mun_ted", "label": "Shri Colloquium & TED-Ed", "group": "events_sports", "tier": "Oracy", "size": 11, "summary": "SDG Model United Nations + TED-Ed Student Talk Club (150+ talks published).", "query": "Show signature events and sports"},
    {"id": "ev_allabout", "label": "All About Series", "group": "events_sports", "tier": "Interdisciplinary", "size": 10, "summary": "Annual themed mini-museums (All About Future, Culture, Maths, Curiosity).", "query": "Show signature events and sports"},

    # 06 Career Cell, Alumni & Educator Careers
    {"id": "dept_career", "label": "Career Counselling Cell", "group": "careers_alumni", "tier": "Department", "size": 15, "summary": "Grades IX–XII continuous career guidance, 1-on-1 roadmaps, LoRs, SOPs & mock interviews.", "query": "Career counselling and university placements"},
    {"id": "car_disha", "label": "Shri Disha & 65+ Univ Fair", "group": "careers_alumni", "tier": "Event", "size": 11, "summary": "12 parallel expert sessions + 65+ visiting universities (100+ network).", "query": "Career counselling and university placements"},
    {"id": "car_shadow", "label": "Job Shadowing (9+ Domains)", "group": "careers_alumni", "tier": "Immersion", "size": 11, "summary": "Mandatory annual immersion across Aviation, Psychology, Data Science, Finance, Design & more.", "query": "Career counselling and university placements"},
    {"id": "car_alumni", "label": "Global University Offers", "group": "careers_alumni", "tier": "Outcomes", "size": 12, "summary": "UC San Diego, Univ. of Toronto, Univ. of Michigan, ANU, OP Jindal, Mahindra Univ., Christ Univ.", "query": "Career counselling and university placements"},
    {"id": "car_educators", "label": "#LookUp & Evaraa Careers", "group": "careers_alumni", "tier": "HR Dept", "size": 11, "summary": "Great Place To Work® educator perks: Evaraa Card, Wellness on Pedals, Walkanda & Shri Milaap.", "query": "Show educator careers and jobs"},

    # 07 Admissions, Safety, Transport & Awards
    {"id": "dept_adm", "label": "Admissions 2027–28", "group": "admissions_awards", "tier": "Department", "size": 15, "summary": "6-step 'Become a Shriite' process · Age criteria (PP1 4y, PP2 5y, Gr1 6y) · School Tours.", "query": "Book a school tour"},
    {"id": "adm_transport", "label": "AC GPS/CCTV Transport", "group": "admissions_awards", "tier": "Operations", "size": 11, "summary": "Air-conditioned twin-city school buses with onboard CCTV & live GPS tracking.", "query": "AC bus transport and infirmary safety"},
    {"id": "adm_safety", "label": "Infirmary, POSH & Hygiene", "group": "admissions_awards", "tier": "Safety", "size": 11, "summary": "2 full-time nurses, on-campus ambulance, KIMS/Rainbow tie-up, POSH/POCSO & daily fumigation.", "query": "AC bus transport and infirmary safety"},
    {"id": "adm_meals", "label": "Nutritionist Meals & Timings", "group": "admissions_awards", "tier": "Services", "size": 10, "summary": "8:20 AM–3:10 PM · Optional nutritionist breakfast/lunch · Healthy no-sweets birthday policy.", "query": "School timings and uniform FAQs"},
    {"id": "awd_cfore", "label": "CFORE #2 Hyd · #15 India", "group": "admissions_awards", "tier": "Ranking", "size": 13, "summary": "Ranked No. 2 in Hyderabad & No. 15 in India among India's Best Day Co-Ed Schools.", "query": "CFORE ranking and awards"},
    {"id": "awd_gptw", "label": "Great Place To Work®", "group": "admissions_awards", "tier": "Award", "size": 11, "summary": "Certified workplace + ET Tech X Excellence + FICCI ARISE Teacher Development + T-Works Innovation.", "query": "CFORE ranking and awards"},
]

GRAPH_EDGES: list[dict[str, str]] = [
    # Core Hub connections
    {"source": "tsus_hub", "target": "story_1420", "type": "includes"},
    {"source": "tsus_hub", "target": "shri_educare", "type": "partners"},
    {"source": "tsus_hub", "target": "three_way", "type": "includes"},
    {"source": "tsus_hub", "target": "dept_exec", "type": "leads"},
    {"source": "tsus_hub", "target": "dept_academics", "type": "delivers"},
    {"source": "tsus_hub", "target": "dept_diff", "type": "includes"},
    {"source": "tsus_hub", "target": "dept_campus", "type": "hosted_at"},
    {"source": "tsus_hub", "target": "dept_events", "type": "includes"},
    {"source": "tsus_hub", "target": "dept_career", "type": "partners"},
    {"source": "tsus_hub", "target": "dept_adm", "type": "supports"},
    {"source": "tsus_hub", "target": "awd_cfore", "type": "awarded"},
    {"source": "tsus_hub", "target": "awd_gptw", "type": "awarded"},

    # Org Structure Hierarchy (Tier 1 -> Tier 2 & 3 -> Leaders -> Departments)
    {"source": "dept_exec", "target": "ldr_sindhura", "type": "leads"},
    {"source": "dept_exec", "target": "ldr_aishwarya", "type": "leads"},
    {"source": "dept_exec", "target": "ldr_jyothi", "type": "leads"},
    {"source": "dept_exec", "target": "dept_acad_lead", "type": "leads"},
    {"source": "dept_exec", "target": "dept_ops", "type": "leads"},
    {"source": "ldr_jyothi", "target": "dept_acad_lead", "type": "leads"},
    {"source": "ldr_jyothi", "target": "three_way", "type": "supports"},
    {"source": "ldr_jyothi", "target": "prog_dayitv", "type": "partners"},
    {"source": "ldr_aishwarya", "target": "dept_campus", "type": "leads"},
    {"source": "ldr_sindhura", "target": "story_1420", "type": "leads"},

    {"source": "dept_acad_lead", "target": "ldr_usha", "type": "leads"},
    {"source": "dept_acad_lead", "target": "ldr_nirupama", "type": "leads"},
    {"source": "dept_acad_lead", "target": "ldr_shweta", "type": "leads"},
    {"source": "dept_acad_lead", "target": "ldr_sandhya", "type": "leads"},
    {"source": "dept_acad_lead", "target": "ldr_pushpa", "type": "leads"},
    {"source": "ldr_usha", "target": "stage_srsec", "type": "leads"},
    {"source": "ldr_usha", "target": "stage_sec", "type": "leads"},
    {"source": "ldr_nirupama", "target": "stage_elem", "type": "leads"},
    {"source": "ldr_nirupama", "target": "stage_prim", "type": "leads"},
    {"source": "ldr_shweta", "target": "stage_mid", "type": "delivers"},
    {"source": "ldr_shweta", "target": "stage_srsec", "type": "delivers"},
    {"source": "ldr_sandhya", "target": "stage_prim", "type": "delivers"},
    {"source": "ldr_sandhya", "target": "prog_sparsh", "type": "supports"},
    {"source": "ldr_pushpa", "target": "diff_sap", "type": "leads"},
    {"source": "ldr_pushpa", "target": "prog_sparsh", "type": "leads"},

    {"source": "dept_ops", "target": "ldr_nisha", "type": "leads"},
    {"source": "dept_ops", "target": "ldr_sarath", "type": "leads"},
    {"source": "ldr_nisha", "target": "car_educators", "type": "leads"},
    {"source": "ldr_nisha", "target": "awd_gptw", "type": "awarded"},
    {"source": "ldr_sarath", "target": "adm_transport", "type": "supports"},
    {"source": "ldr_sarath", "target": "adm_safety", "type": "supports"},
    {"source": "ldr_sarath", "target": "dept_campus", "type": "supports"},

    # Academics -> Stages -> Streams -> Facilities & Differentiators
    {"source": "shri_educare", "target": "dept_academics", "type": "delivers"},
    {"source": "dept_academics", "target": "stage_elem", "type": "delivers"},
    {"source": "dept_academics", "target": "stage_prim", "type": "delivers"},
    {"source": "dept_academics", "target": "stage_mid", "type": "delivers"},
    {"source": "dept_academics", "target": "stage_sec", "type": "delivers"},
    {"source": "dept_academics", "target": "stage_srsec", "type": "delivers"},
    {"source": "stage_srsec", "target": "stream_sci", "type": "delivers"},
    {"source": "stage_srsec", "target": "stream_com", "type": "delivers"},
    {"source": "stage_srsec", "target": "stream_hum", "type": "delivers"},
    {"source": "stage_srsec", "target": "prog_bizdom", "type": "includes"},
    {"source": "stage_srsec", "target": "dept_career", "type": "partners"},
    {"source": "stage_sec", "target": "dept_career", "type": "partners"},

    # Differentiators Cross-Links
    {"source": "dept_diff", "target": "diff_wonder", "type": "includes"},
    {"source": "dept_diff", "target": "diff_rr", "type": "includes"},
    {"source": "dept_diff", "target": "diff_writers", "type": "includes"},
    {"source": "dept_diff", "target": "diff_sap", "type": "includes"},
    {"source": "dept_diff", "target": "diff_ecp", "type": "includes"},
    {"source": "dept_diff", "target": "prog_sparsh", "type": "includes"},
    {"source": "dept_diff", "target": "prog_dayitv", "type": "includes"},
    {"source": "dept_diff", "target": "prog_bizdom", "type": "includes"},
    {"source": "stage_elem", "target": "diff_wonder", "type": "includes"},
    {"source": "stage_prim", "target": "diff_rr", "type": "includes"},
    {"source": "stage_prim", "target": "diff_writers", "type": "includes"},
    {"source": "stage_mid", "target": "diff_sap", "type": "includes"},
    {"source": "story_1420", "target": "diff_ecp", "type": "supports"},
    {"source": "story_1420", "target": "prog_dayitv", "type": "supports"},

    # Campus & Facilities Cross-Links
    {"source": "dept_campus", "target": "fac_arcade", "type": "hosted_at"},
    {"source": "dept_campus", "target": "fac_wonder", "type": "hosted_at"},
    {"source": "dept_campus", "target": "fac_dens", "type": "hosted_at"},
    {"source": "dept_campus", "target": "fac_steam", "type": "hosted_at"},
    {"source": "dept_campus", "target": "fac_arts", "type": "hosted_at"},
    {"source": "dept_campus", "target": "fac_sports", "type": "hosted_at"},
    {"source": "diff_wonder", "target": "fac_wonder", "type": "hosted_at"},
    {"source": "stage_elem", "target": "fac_wonder", "type": "hosted_at"},
    {"source": "diff_rr", "target": "fac_dens", "type": "hosted_at"},
    {"source": "stage_mid", "target": "fac_steam", "type": "hosted_at"},
    {"source": "stream_sci", "target": "fac_steam", "type": "hosted_at"},
    {"source": "fac_arcade", "target": "dept_academics", "type": "supports"},

    # Events, Houses & Sports Cross-Links
    {"source": "dept_events", "target": "ev_houses", "type": "includes"},
    {"source": "dept_events", "target": "ev_khel", "type": "includes"},
    {"source": "dept_events", "target": "ev_utsav", "type": "includes"},
    {"source": "dept_events", "target": "ev_mun_ted", "type": "includes"},
    {"source": "dept_events", "target": "ev_allabout", "type": "includes"},
    {"source": "ev_khel", "target": "fac_sports", "type": "hosted_at"},
    {"source": "ev_houses", "target": "ev_khel", "type": "supports"},
    {"source": "ev_utsav", "target": "fac_arts", "type": "hosted_at"},
    {"source": "stage_sec", "target": "ev_mun_ted", "type": "includes"},
    {"source": "stage_mid", "target": "ev_allabout", "type": "includes"},

    # Career Cell & Alumni Outcomes
    {"source": "dept_career", "target": "car_disha", "type": "includes"},
    {"source": "dept_career", "target": "car_shadow", "type": "includes"},
    {"source": "dept_career", "target": "car_alumni", "type": "partners"},
    {"source": "stream_sci", "target": "car_alumni", "type": "partners"},
    {"source": "stream_com", "target": "car_alumni", "type": "partners"},
    {"source": "stream_hum", "target": "car_alumni", "type": "partners"},
    {"source": "prog_bizdom", "target": "car_shadow", "type": "partners"},
    {"source": "car_educators", "target": "awd_gptw", "type": "awarded"},

    # Admissions, Safety, Meals & Awards
    {"source": "dept_adm", "target": "adm_transport", "type": "supports"},
    {"source": "dept_adm", "target": "adm_safety", "type": "supports"},
    {"source": "dept_adm", "target": "adm_meals", "type": "supports"},
    {"source": "dept_adm", "target": "stage_elem", "type": "supports"},
    {"source": "dept_adm", "target": "stage_srsec", "type": "supports"},
    {"source": "adm_meals", "target": "fac_arts", "type": "hosted_at"},
    {"source": "dept_academics", "target": "awd_cfore", "type": "awarded"},
    {"source": "fac_sports", "target": "awd_cfore", "type": "awarded"},
]


def get_knowledge_graph_payload(focus_group: str = "all") -> dict[str, Any]:
    return {
        "title": "TSUS Hyderabad — Knowledge Graph",
        "focus": focus_group or "all",
        "groups": GRAPH_GROUPS,
        "edgeTypes": GRAPH_EDGE_TYPES,
        "nodes": GRAPH_NODES,
        "edges": GRAPH_EDGES,
        "stats": {
            "nodes": len(GRAPH_NODES),
            "edges": len(GRAPH_EDGES),
            "departments": len(GRAPH_GROUPS),
            "edge_types": len(GRAPH_EDGE_TYPES),
        },
    }
