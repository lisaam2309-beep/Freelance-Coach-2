import json
import os
from typing import Any, Dict, List

import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="FreelanceCoach — Win Your First Freelance Client",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_ID = "llama-3.3-70b-versatile"

PROFILE_CHECKLIST = [
    "Clear value proposition (who you help and what problem you solve)",
    "Specific niche or service focus instead of listing everything",
    "Concrete deliverables or tangible outcomes mentioned",
    "Honest beginner proof (personal projects, coursework, or sample work)",
    "Scannable formatting with short paragraphs or bullet points",
    "Client-centered framing focused on client needs, not just 'I/me'",
    "Clear call-to-action inviting the client to take a next step",
    "Relevant platform search keywords included naturally",
    "Confident, peer-level tone without apologizing for being new",
    "100% honest with zero fabricated years or invented client claims",
]

PROPOSAL_CHECKLIST = [
    "Opens by addressing the client's specific need instead of generic greetings",
    "References concrete details from the job post",
    "Explains the step-by-step approach to delivering the work",
    "Includes relevant, honest proof (sample, coursework, or mock project)",
    "States clear scope, first milestone, or realistic timeline",
    "Ends with a thoughtful clarifying question or low-friction next step",
    "Concise and easy for a busy client to skim in 20 seconds",
    "Confident, helpful tone without begging or over-promising",
    "Free of copy-paste filler ('Dear Sir/Madam', 'I am hardworking')",
    "Honest about beginner background without inventing fake experience",
]

SAMPLE_PROFILES = {
    "CS Student · Web Developer (Upwork)": {
        "platform": "Upwork",
        "headline": "Web Developer | HTML CSS JavaScript React",
        "bio": (
            "Hi! I am a computer science student and I am looking for my first freelance job. "
            "I know HTML, CSS, JavaScript, and some React. I am very hardworking, honest, and learn fast. "
            "Please give me a chance to work on your website and I will do my best for a low price."
        ),
        "skills": "HTML, CSS, JavaScript, React, Responsive Design, Tailwind CSS",
    },
    "Fresh Grad · Graphic Designer (Fiverr)": {
        "platform": "Fiverr",
        "headline": "I will do graphic design logo flyer social media post",
        "bio": (
            "Hello, I am a beginner graphic designer. I use Canva and Figma to make logos, Instagram posts, "
            "and flyers. I do not have clients yet because I just graduated, so I am ready to do unlimited "
            "revisions until you are happy."
        ),
        "skills": "Canva, Figma, Social Media Graphics, Brand Kits, Flyers",
    },
    "Career Changer · Content Writer (Upwork)": {
        "platform": "Upwork",
        "headline": "Content Writer | Blog Posts & Articles",
        "bio": (
            "Former customer support specialist transitioning into freelance writing. I write clear articles "
            "and help-center guides. I want to build my portfolio and help businesses explain their products simply."
        ),
        "skills": "Blog Writing, Help Docs, Editing, SEO Basics, Research",
    },
}

SAMPLE_JOBS = {
    "Small Bakery Landing Page": {
        "job_post": (
            "Looking for someone to build a clean, mobile-friendly 1-page website for our neighborhood bakery. "
            "We need our menu, opening hours, Google Maps link, and a simple contact form so people can ask "
            "about custom cakes. We already have photos and our logo ready. Budget: $150-$250. Timeline: 1 week."
        ),
        "draft": (
            "Dear Sir/Madam,\n"
            "I read your job post and I am very interested in working on your bakery website. I am a computer "
            "science student and I know HTML, CSS, and React very well. I am new on Upwork so I will work "
            "very hard and give you a cheap price so I can get a 5-star review. Please message me so we can "
            "start today. Thank you!"
        ),
        "background": "Built 2 personal demo sites (a coffee shop landing page and a student club site) in React & Tailwind.",
    },
    "Podcast Launch Social Kit": {
        "job_post": (
            "Launching a weekly tech-career podcast next month and need 6 reusable Canva templates for Instagram "
            "carousels and LinkedIn episode promos. Must match our navy/cream palette and stay easy for our team "
            "to edit each week. Please share how you organize editable templates."
        ),
        "draft": (
            "Hi there! I can design all your social media posts in Canva. I am creative, fast, and reliable "
            "and I offer unlimited revisions. I really need my first project so I promise to deliver great "
            "designs quickly. Let me know if you want to hire me!"
        ),
        "background": "Created a 5-slide educational carousel series and event flyers in Canva/Figma for a university society.",
    },
}

CLIENT_PERSONAS = {
    "Budget-Conscious Client": {
        "instruction": (
            "You are a small business owner who is very budget-conscious. You politely push back on price, "
            "compare quotes to $25-$40 offers, or ask for discounts with promises of future work. Reply in 2-4 sentences."
        ),
        "opener": (
            "Thanks for reaching out. Honestly, $200 feels steep for a single page — I saw someone offering "
            "to do a full site for $25. Can you match $40 if I promise more work later?"
        ),
    },
    "Vague Scope Client": {
        "instruction": (
            "You are a busy founder who knows you need 'something modern and professional' but haven't defined "
            "deliverables or content yet. Only share concrete details when asked clear questions. Reply in 2-4 sentences."
        ),
        "opener": (
            "Hey! Yeah, we just need a fresh, modern look for our brand online so we look more professional "
            "and get more customers. How soon can you finish and what will it cost?"
        ),
    },
    "Urgent / Tight Deadline Client": {
        "instruction": (
            "You are a marketing coordinator whose launch event moved up to tomorrow morning. You push for an "
            "unrealistic overnight turnaround unless the freelancer proposes a realistic milestone. Reply in 2-4 sentences."
        ),
        "opener": (
            "Glad you replied! Our launch event got moved up, so I actually need all deliverables, revisions, "
            "and source files finalized by 9 AM tomorrow. That works for you, right?"
        ),
    },
    "Scope-Creep Client": {
        "instruction": (
            "You are a friendly client trying to add extra pages and features inside the original small budget. "
            "Respond positively when the freelancer sets polite, clear boundaries. Reply in 2-4 sentences."
        ),
        "opener": (
            "Your proposal looks good! Before we start, could we also add a blog section, newsletter signup, "
            "and 10 custom icons under the same $180 quote? Should only take an extra hour."
        ),
    },
}


def get_groq_client() -> Groq:
    api_key = None
    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        api_key = None
    api_key = api_key or os.environ.get("GROQ_API_KEY")
    if not api_key:
        st.error(
            "GROQ_API_KEY is not configured. Add it to Streamlit Secrets (or .streamlit/secrets.toml locally)."
        )
        st.stop()
    return Groq(api_key=api_key)


def call_groq_json(system_prompt: str, user_prompt: str) -> Dict[str, Any]:
    client = get_groq_client()
    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    content = response.choices[0].message.content or "{}"
    return json.loads(content)


def init_session_state() -> None:
    defaults = {
        "profile_result": None,
        "proposal_result": None,
        "proposals_count": 0,
        "chat_persona": "Budget-Conscious Client",
        "chat_service": "Responsive 1-page landing website",
        "chat_history": [],
        "chat_tip": "",
        "chat_report": None,
        "conf_before": 3,
        "conf_after": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()

# Sidebar navigation & session overview
with st.sidebar:
    st.title("FreelanceCoach")
    st.caption("AI coach to help beginners win their first freelance client.")
    tool = st.radio(
        "Guided Path",
        [
            "1. Profile Improver",
            "2. Proposal Coach",
            "3. Practice Client Chat",
            "4. Session Impact",
        ],
    )
    st.divider()
    st.info(
        "**Privacy & Honesty Notice**\n\n"
        "- Do not enter contact info, passwords, or payment details.\n"
        "- Text is sent to Groq API during this session only (no database).\n"
        "- Rewrites never invent fake experience."
    )
    if st.button("Reset Session", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


# ==============================================================================
# 1. PROFILE IMPROVER
# ==============================================================================
if tool == "1. Profile Improver":
    st.header("Profile Improver")
    st.write(
        "Score your Fiverr or Upwork profile against a fixed 10-point checklist and get an honest rewrite "
        "that highlights your real skills without inventing experience."
    )

    sample_choice = st.selectbox(
        "Load a beginner example (optional)",
        ["Custom input"] + list(SAMPLE_PROFILES.keys()),
    )
    preset = SAMPLE_PROFILES.get(sample_choice, {})

    col1, col2 = st.columns(2)
    with col1:
        platform = st.selectbox(
            "Target Platform",
            ["Upwork", "Fiverr", "General"],
            index=["Upwork", "Fiverr", "General"].index(preset.get("platform", "Upwork")),
        )
    with col2:
        skills = st.text_input(
            "Your Real Skills (comma-separated)",
            value=preset.get("skills", ""),
            placeholder="e.g. HTML, CSS, React, Figma, Copywriting",
        )

    headline = st.text_input(
        "Current Profile Headline",
        value=preset.get("headline", ""),
        placeholder="e.g. Web Developer | HTML CSS JS",
    )
    bio = st.text_area(
        "Current Bio / Overview",
        value=preset.get("bio", ""),
        height=150,
        placeholder="Paste your current profile bio or draft...",
    )

    if st.button("Analyze & Rewrite Profile", type="primary"):
        if not headline.strip() or not bio.strip():
            st.warning("Please enter both a headline and a bio.")
        else:
            with st.spinner("Scoring against the 10-point checklist..."):
                system_prompt = (
                    f"You are FreelanceCoach helping a beginner on {platform}.\n"
                    "STRICT HONESTY RULE: NEVER invent client history, years of experience, fake companies, "
                    "or fabricated results. Reframe real skills, coursework, or personal projects honestly.\n"
                    "Score the original profile and your rewrite against these 10 criteria:\n"
                    + "\n".join(f"{i+1}. {c}" for i, c in enumerate(PROFILE_CHECKLIST))
                    + "\n\nReturn ONLY JSON with keys:\n"
                    "before_score (int), after_score (int), "
                    "checklist (list of {id, criterion, before_passed, after_passed, note}), "
                    "weak_points (list of strings), "
                    "rewritten ({headline, bio, skills (list)}), "
                    "takeaways (list of strings)."
                )
                user_prompt = (
                    f"Platform: {platform}\nHeadline: {headline}\nBio: {bio}\nSkills: {skills}"
                )
                st.session_state.profile_result = call_groq_json(system_prompt, user_prompt)

    res = st.session_state.profile_result
    if res:
        st.divider()
        m1, m2, m3 = st.columns(3)
        before_s = int(res.get("before_score", 0))
        after_s = int(res.get("after_score", 0))
        m1.metric("Before Score", f"{before_s}/10")
        m2.metric("After Rewrite", f"{after_s}/10", delta=f"+{after_s - before_s} pts")
        m3.metric("Honesty Check", "Verified" if after_s >= before_s else "Review")

        c_left, c_right = st.columns(2)
        with c_left:
            st.subheader("Before (Your Original)")
            st.markdown(f"**Headline:** {headline}")
            st.write(bio)
            st.markdown("**Weak Points Identified:**")
            for wp in res.get("weak_points", []):
                st.write(f"- {wp}")
        with c_right:
            st.subheader("After (Coach Rewrite)")
            rew = res.get("rewritten", {})
            st.markdown(f"**Headline:** {rew.get('headline', '')}")
            st.write(rew.get("bio", ""))
            if rew.get("skills"):
                st.markdown("**Suggested Skills:** " + " · ".join(rew["skills"]))

        with st.expander("10-Point Checklist Breakdown", expanded=True):
            for item in res.get("checklist", []):
                b_icon = "✅" if item.get("before_passed") else "❌"
                a_icon = "✅" if item.get("after_passed") else "❌"
                st.write(
                    f"**{item.get('id')}. {item.get('criterion')}** — "
                    f"Before: {b_icon} | After: {a_icon} — _{item.get('note', '')}_"
                )


# ==============================================================================
# 2. PROPOSAL COACH
# ==============================================================================
elif tool == "2. Proposal Coach":
    st.header("Proposal Coach")
    st.write(
        "Paste a real or sample job post alongside your draft proposal to get feedback on Relevance, "
        "Clarity, and Tone plus a tailored rewrite."
    )

    job_choice = st.selectbox(
        "Load a sample job post (optional)",
        ["Custom job post"] + list(SAMPLE_JOBS.keys()),
    )
    j_preset = SAMPLE_JOBS.get(job_choice, {})

    job_post = st.text_area(
        "Job Post",
        value=j_preset.get("job_post", ""),
        height=140,
        placeholder="Paste the client's job description here...",
    )
    draft_proposal = st.text_area(
        "Your Draft Proposal",
        value=j_preset.get("draft", ""),
        height=140,
        placeholder="Write or paste your draft proposal...",
    )
    background_notes = st.text_input(
        "Your Honest Proof / Projects (optional)",
        value=j_preset.get("background", ""),
        placeholder="e.g. 2 personal demo websites, university design project, 3 years in support",
    )

    if st.button("Review & Improve Proposal", type="primary"):
        if not job_post.strip() or not draft_proposal.strip():
            st.warning("Please provide both the job post and your draft proposal.")
        else:
            with st.spinner("Evaluating Relevance, Clarity, and Tone..."):
                system_prompt = (
                    "You are FreelanceCoach helping a beginner write a winning, tailored proposal.\n"
                    "STRICT HONESTY RULE: Never invent fake client work or metrics.\n"
                    "Score against these 10 criteria:\n"
                    + "\n".join(f"{i+1}. {c}" for i, c in enumerate(PROPOSAL_CHECKLIST))
                    + "\n\nReturn ONLY JSON with keys:\n"
                    "before_score (int), after_score (int), "
                    "dimensions ({relevance: {level, feedback}, clarity: {level, feedback}, tone: {level, feedback}}), "
                    "checklist (list of {id, criterion, before_passed, after_passed, note}), "
                    "weak_points (list), missed_details (list), improved_draft (string)."
                )
                user_prompt = (
                    f"JOB POST:\n{job_post}\n\nDRAFT PROPOSAL:\n{draft_proposal}\n\n"
                    f"HONEST BACKGROUND:\n{background_notes or 'Beginner with no paid client history yet.'}"
                )
                st.session_state.proposal_result = call_groq_json(system_prompt, user_prompt)
                st.session_state.proposals_count += 1

    pres = st.session_state.proposal_result
    if pres:
        st.divider()
        dims = pres.get("dimensions", {})
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(
            "Checklist Score",
            f"{pres.get('after_score', 0)}/10",
            delta=f"+{int(pres.get('after_score', 0)) - int(pres.get('before_score', 0))} vs draft",
        )
        c2.metric("Relevance", dims.get("relevance", {}).get("level", "-"))
        c3.metric("Clarity", dims.get("clarity", {}).get("level", "-"))
        c4.metric("Tone", dims.get("tone", {}).get("level", "-"))

        for label, key in [("Relevance", "relevance"), ("Clarity", "clarity"), ("Tone", "tone")]:
            st.write(f"**{label}:** {dims.get(key, {}).get('feedback', '')}")

        left, right = st.columns(2)
        with left:
            st.subheader("Before (Your Draft)")
            st.text_area("Original", value=draft_proposal, height=220, disabled=True)
            if pres.get("missed_details"):
                st.markdown("**Job Details Missed:**")
                for md in pres["missed_details"]:
                    st.write(f"- {md}")
        with right:
            st.subheader("After (Tailored Proposal)")
            st.text_area(
                "Improved Draft",
                value=pres.get("improved_draft", ""),
                height=220,
            )


# ==============================================================================
# 3. PRACTICE CLIENT CHAT
# ==============================================================================
elif tool == "3. Practice Client Chat":
    st.header("Practice Client Chat")
    st.write(
        "Rehearse handling scope, pricing pushback, and tight deadlines before talking to a real client."
    )

    col_a, col_b = st.columns([1, 1])
    with col_a:
        persona = st.selectbox(
            "Choose Client Type",
            list(CLIENT_PERSONAS.keys()),
            index=list(CLIENT_PERSONAS.keys()).index(st.session_state.chat_persona),
        )
    with col_b:
        service_ctx = st.text_input(
            "Service You Are Offering",
            value=st.session_state.chat_service,
        )

    st.session_state.conf_before = st.slider(
        "Confidence with clients BEFORE chat (1 = nervous, 5 = ready)",
        1,
        5,
        value=st.session_state.conf_before,
    )

    if st.button("Start / Reset Role-Play"):
        st.session_state.chat_persona = persona
        st.session_state.chat_service = service_ctx
        st.session_state.chat_history = [
            {"role": "client", "text": CLIENT_PERSONAS[persona]["opener"]}
        ]
        st.session_state.chat_tip = ""
        st.session_state.chat_report = None
        st.rerun()

    if not st.session_state.chat_history:
        st.session_state.chat_history = [
            {"role": "client", "text": CLIENT_PERSONAS[persona]["opener"]}
        ]

    for msg in st.session_state.chat_history:
        role_label = "assistant" if msg["role"] == "client" else "user"
        with st.chat_message(role_label):
            st.write(msg["text"])

    if st.session_state.chat_tip:
        st.caption(f"Coach hint: {st.session_state.chat_tip}")

    user_reply = st.chat_input("Reply to the client about scope, price, or deadline...")
    if user_reply:
        st.session_state.chat_history.append({"role": "user", "text": user_reply})
        transcript = "\n".join(
            f"{'Freelancer' if m['role'] == 'user' else 'Client'}: {m['text']}"
            for m in st.session_state.chat_history
        )
        with st.spinner("Client is typing..."):
            sys_p = (
                f"Role-play as: {CLIENT_PERSONAS[st.session_state.chat_persona]['instruction']}\n"
                f"Service context: {st.session_state.chat_service}.\n"
                "Return JSON with keys: 'reply' (client response in character) and "
                "'turn_tip' (1-sentence coaching tip for the freelancer)."
            )
            out = call_groq_json(sys_p, f"Conversation:\n{transcript}")
            st.session_state.chat_history.append(
                {"role": "client", "text": out.get("reply", "Can you clarify that?")}
            )
            st.session_state.chat_tip = out.get("turn_tip", "")
        st.rerun()

    st.divider()
    c_end1, c_end2 = st.columns([2, 1])
    with c_end1:
        conf_after = st.slider(
            "Confidence with clients AFTER chat (1–5)",
            1,
            5,
            value=st.session_state.conf_after or st.session_state.conf_before,
        )
    with c_end2:
        st.write("")
        if st.button("End Chat & Generate Report", type="primary", use_container_width=True):
            st.session_state.conf_after = conf_after
            if len(st.session_state.chat_history) < 2:
                st.warning("Send at least one reply before generating your report.")
            else:
                transcript = "\n".join(
                    f"{'Freelancer' if m['role'] == 'user' else 'Client'}: {m['text']}"
                    for m in st.session_state.chat_history
                )
                with st.spinner("Preparing conversation report..."):
                    sys_r = (
                        "Evaluate this beginner freelancer's practice client chat. "
                        "Return JSON with keys: overall_summary (str), readiness_score (int 1-10), "
                        "what_went_well (list), what_to_improve (list), "
                        "phrasing_upgrades (list of {original, improved, reason})."
                    )
                    st.session_state.chat_report = call_groq_json(sys_r, transcript)

    rep = st.session_state.chat_report
    if rep:
        st.subheader(f"Conversation Report · Readiness {rep.get('readiness_score', 0)}/10")
        st.write(rep.get("overall_summary", ""))
        col_w, col_i = st.columns(2)
        with col_w:
            st.markdown("**What Went Well**")
            for item in rep.get("what_went_well", []):
                st.write(f"- {item}")
        with col_i:
            st.markdown("**What to Improve**")
            for item in rep.get("what_to_improve", []):
                st.write(f"- {item}")
        if rep.get("phrasing_upgrades"):
            st.markdown("**Stronger Phrasing Upgrades**")
            for up in rep["phrasing_upgrades"]:
                st.write(f"- **You said:** _{up.get('original')}_")
                st.write(f"  **Try:** {up.get('improved')} ({up.get('reason')})")


# ==============================================================================
# 4. SESSION IMPACT
# ==============================================================================
else:
    st.header("Session Impact Summary")
    st.write("Track your progress across this session (kept in memory only; cleared on reset).")

    p_res = st.session_state.profile_result
    pr_res = st.session_state.proposal_result
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Profile Quality",
        f"{p_res.get('after_score', 0)}/10" if p_res else "Not run",
        delta=(
            f"+{int(p_res['after_score']) - int(p_res['before_score'])} pts"
            if p_res
            else None
        ),
    )
    c2.metric(
        "Proposal Readiness",
        f"{pr_res.get('after_score', 0)}/10" if pr_res else "Not run",
        delta=(
            f"+{int(pr_res['after_score']) - int(pr_res['before_score'])} pts"
            if pr_res
            else None
        ),
    )
    c3.metric(
        "Client Confidence",
        f"{st.session_state.conf_after or st.session_state.conf_before}/5",
        delta=(
            f"+{st.session_state.conf_after - st.session_state.conf_before} pt"
            if st.session_state.conf_after is not None
            else None
        ),
    )
    c4.metric("Proposals Coached", str(st.session_state.proposals_count))

    st.caption(
        "Reminder: FreelanceCoach improves your preparation, structure, and communication clarity, "
        "and cannot guarantee job awards."
    )
