import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyD-oclw_-BUsD-r09HfCtqx5t7v36FWAyo"

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Viral Finance (USA • Long Form • Small Channels)")

# Input Fields
days = st.number_input(
    "Enter Days to Search (1-30):",
    min_value=1,
    max_value=30,
    value=5
)

# Finance Keywords
keywords = [
    "Stock market crash explained",
    "Recession explained",
    "Passive income explained",
    "How money works",
    "Why inflation is killing savings",
    "Investing for beginners",
    "Financial mistakes people make",
    "Why most investors lose money",
    "Index funds explained",
    "Crypto crash explained",
    "Bitcoin explained",
    "How banks really make money",
    "Money psychology explained",
    "Debt trap explained",
    "Financial freedom explained"
]

if st.button("Fetch Data"):
    try:
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        for keyword in keywords:
            st.write(f"Searching for: {keyword}")

            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 5,
                "videoDuration": "long",   # ✅ NO SHORTS
                "regionCode": "US",        # ✅ USA ONLY
                "key": API_KEY,
            }

            response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            data = response.json()

            if "items" not in data or not data["items"]:
                continue

            videos = data["items"]

            video_ids = [v["id"]["videoId"] for v in videos]
            channel_ids = [v["snippet"]["channelId"] for v in videos]

            # Video stats
            stats_response = requests.get(
                YOUTUBE_VIDEO_URL,
                params={
                    "part": "statistics",
                    "id": ",".join(video_ids),
                    "key": API_KEY
                }
            )
            stats_data = stats_response.json()

            # Channel stats
            channel_response = requests.get(
                YOUTUBE_CHANNEL_URL,
                params={
                    "part": "statistics",
                    "id": ",".join(channel_ids),
                    "key": API_KEY
                }
            )
            channel_data = channel_response.json()

            if "items" not in stats_data or "items" not in channel_data:
                continue

            for video, stat, channel in zip(videos, stats_data["items"], channel_data["items"]):

                subs = int(channel["statistics"].get("subscriberCount", 0))

                # ✅ SUBSCRIBER RANGE FILTER
                if subs < 700 or subs > 3000:
                    continue

                title = video["snippet"]["title"]
                description = video["snippet"].get("description", "")[:200]
                video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                views = int(stat["statistics"].get("viewCount", 0))

                all_results.append({
                    "Title": title,
                    "Description": description,
                    "URL": video_url,
                    "Views": views,
                    "Subscribers": subs
                })

        if all_results:
            st.success(f"Found {len(all_results)} USA long-form finance videos")
            for r in all_results:
                st.markdown(
                    f"""
                    **Title:** {r['Title']}  
                    **Description:** {r['Description']}  
                    **URL:** [Watch Video]({r['URL']})  
                    **Views:** {r['Views']}  
                    **Subscribers:** {r['Subscribers']}
                    ---
                    """
                )
        else:
            st.warning("No matching USA long-form finance videos found.")

    except Exception as e:
        st.error(f"Error: {e}")
