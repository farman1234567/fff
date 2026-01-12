import streamlit as st
import requests
from datetime import datetime, timedelta
import isodate

# ========================
# YOUTUBE API CONFIG
# ========================
API_KEY = "AIzaSyDiTQuy87y097i6Ya7M8joNSH4hKyM2-dU"

SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"

# ========================
# STREAMLIT UI
# ========================
st.set_page_config(
    page_title="Echoes of Napoleon – History Content Engine",
    layout="wide"
)

st.title("🏛️ Echoes of Napoleon – Trend Alerts, Scripts & Thumbnails")

days = st.number_input("Search videos from last X days", 1, 30, 7)
min_views = st.number_input("Minimum views", value=8000, step=1000)
max_subs = st.number_input("Maximum channel subscribers", value=3000, step=500)

MIN_DURATION_MINUTES = 5  # HARD NO-SHORTS FILTER

# ========================
# HISTORY KEYWORDS
# ========================
keywords = [
    "Napoleonic Wars documentary",
    "Napoleon Bonaparte history",
    "Peninsular War explained",
    "Battle of Waterloo explained",
    "Why Napoleon failed",
    "French Revolution documentary",
    "Empires that collapsed documentary",
    "Military history explained",
    "Greatest generals in history",
    "Rise and fall of empires"
]

# ========================
# HELPERS
# ========================
def yt_get(url, params):
    r = requests.get(url, params=params)
    r.raise_for_status()
    return r.json()

def duration_to_seconds(iso):
    return int(isodate.parse_duration(iso).total_seconds())

# ========================
# NAPOLEON SCRIPT GENERATOR
# ========================
def generate_napoleon_script(title, keyword):
    return f"""
{title}

Europe was holding its breath.

What began as a calculated decision — made with confidence and ambition — would soon evolve into one of history’s most instructive moments.

At the center of this story lies {keyword.lower()}.

At the time, power in Europe was not measured only in armies, but in perception. To appear unstoppable was often enough to bend nations to your will.

And for a time, that illusion held.

But history has a way of resisting certainty.

As events unfolded, small miscalculations began to compound. Supply lines stretched thin. Resistance hardened. What once seemed inevitable slowly became fragile.

Then came the turning point.

Not a single dramatic defeat — but a realization. Victory would no longer come swiftly. Every mile forward demanded blood, time, and resolve.

When the dust finally settled, the consequences reshaped Europe.

Borders shifted. Legends fractured. And a lesson was written clearly for those willing to see it:

Power is never permanent.  
And even the greatest empires leave echoes behind.

This was not merely a campaign.  
It was a warning — carved into history.
"""

# ========================
# THUMBNAIL PROMPT GENERATOR
# ========================
def generate_thumbnail_prompt(title):
    return f"""
Ultra-cinematic YouTube thumbnail for a historical documentary.

Main subject:
Napoleon Bonaparte in dramatic three-quarter profile, intense expression, wearing a dark military coat and bicorne hat.

Scene:
Stormy European battlefield in the background, smoke, distant cannons, collapsing flags, war-torn landscape.

Mood & Lighting:
High contrast, cinematic lighting, strong rim light on Napoleon’s face, dark moody shadows, epic historical tone.

Visual Style:
Ultra-realistic, painterly realism, 8K detail, dramatic depth of field, sharp focus on face, blurred background.

Composition:
Napoleon placed on the right third, negative space on the left for bold text.
No text included.

Emotion:
Power, downfall, fate, inevitability.

Aspect Ratio:
16:9, YouTube thumbnail optimized.

Inspired by:
Ridley Scott historical epics, Netflix documentary thumbnails.

Title context:
"{title}"
"""

# ========================
# MAIN LOGIC
# ========================
if st.button("🚨 Scan for History Trend Opportunities"):
    start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
    results = []

    for keyword in keywords:
        st.write(f"🔍 Searching: **{keyword}**")

        search_params = {
            "part": "snippet",
            "q": keyword,
            "type": "video",
            "order": "viewCount",
            "publishedAfter": start_date,
            "maxResults": 15,
            "videoDuration": "medium",
            "key": API_KEY
        }

        search_data = yt_get(SEARCH_URL, search_params)
        videos = search_data.get("items", [])

        if not videos:
            continue

        video_ids = [v["id"]["videoId"] for v in videos]
        channel_ids = list(set(v["snippet"]["channelId"] for v in videos))

        video_data = yt_get(VIDEOS_URL, {
            "part": "statistics,contentDetails",
            "id": ",".join(video_ids),
            "key": API_KEY
        })

        video_map = {
            v["id"]: {
                "views": int(v["statistics"].get("viewCount", 0)),
                "duration": duration_to_seconds(v["contentDetails"]["duration"])
            }
            for v in video_data.get("items", [])
        }

        channel_data = yt_get(CHANNELS_URL, {
            "part": "statistics",
            "id": ",".join(channel_ids),
            "key": API_KEY
        })

        channel_map = {
            c["id"]: int(c["statistics"].get("subscriberCount", 0))
            for c in channel_data.get("items", [])
        }

        for v in videos:
            vid = v["id"]["videoId"]
            cid = v["snippet"]["channelId"]

            if vid not in video_map or cid not in channel_map:
                continue

            views = video_map[vid]["views"]
            duration = video_map[vid]["duration"]
            subs = channel_map[cid]

            published = datetime.fromisoformat(
                v["snippet"]["publishedAt"].replace("Z", "+00:00")
            )
            age_days = (datetime.utcnow().astimezone() - published).days

            if duration < MIN_DURATION_MINUTES * 60:
                continue
            if views < min_views or subs > max_subs:
                continue

            trend_flags = []
            if views >= subs * 5:
                trend_flags.append("🔥 Views/Subs Explosion")
            if age_days <= 3 and views >= 8000:
                trend_flags.append("⚡ Fast Early Growth")
            if views >= 50000:
                trend_flags.append("🚀 Breakout Video")

            results.append({
                "title": v["snippet"]["title"],
                "url": f"https://www.youtube.com/watch?v={vid}",
                "views": views,
                "subs": subs,
                "duration": duration // 60,
                "keyword": keyword,
                "trend": trend_flags
            })

    if results:
        st.success(f"🚨 {len(results)} History Opportunities Found!")
        results.sort(key=lambda x: (len(x["trend"]), x["views"]), reverse=True)

        for r in results:
            st.markdown(
                f"""
### 📜 {r['title']}
**Trend Signals:** {' | '.join(r['trend']) if r['trend'] else 'Normal'}  
⏱ Duration: **{r['duration']} min**  
👁 Views: **{r['views']:,}**  
👥 Subs: **{r['subs']:,}**  
🔗 [Watch Video]({r['url']})
"""
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("🎬 Generate Napoleon Script", key=f"script_{r['url']}"):
                    script = generate_napoleon_script(r["title"], r["keyword"])
                    st.text_area(
                        "Napoleon-Style Voice-Over Script",
                        script,
                        height=360
                    )

            with col2:
                if st.button("🖼️ Generate Thumbnail Prompt", key=f"thumb_{r['url']}"):
                    prompt = generate_thumbnail_prompt(r["title"])
                    st.text_area(
                        "Thumbnail Prompt (Midjourney / Leonardo / SD)",
                        prompt,
                        height=360
                    )

            st.write("---")
    else:
        st.warning("No trend opportunities found.")
