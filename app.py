import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from googleapiclient.discovery import build

# ==============================
# 🔑 ENTER YOUR API KEY HERE
# ==============================
API_KEY = "PASTE_YOUR_API_KEY_HERE"

youtube = build("youtube", "v3", developerKey=API_KEY)

st.title("📊 YouTube Data Dashboard")

# ==============================
# 🔎 Channel ID Input
# ==============================
channel_id = st.text_input("Enter YouTube Channel ID")

if channel_id:

    # ==============================
    # Get Channel Details
    # ==============================
    channel_request = youtube.channels().list(
        part="snippet,statistics,contentDetails",
        id=channel_id
    )
    channel_response = channel_request.execute()

    if len(channel_response["items"]) == 0:
        st.error("Invalid Channel ID")
    else:
        channel_data = channel_response["items"][0]

        st.subheader("📌 Channel Information")

        st.write("Channel Name:", channel_data["snippet"]["title"])
        st.write("Subscribers:", channel_data["statistics"]["subscriberCount"])
        st.write("Total Views:", channel_data["statistics"]["viewCount"])
        st.write("Total Videos:", channel_data["statistics"]["videoCount"])

        # ==============================
        # Get Upload Playlist ID
        # ==============================
        playlist_id = channel_data["contentDetails"]["relatedPlaylists"]["uploads"]

        videos = []
        next_page_token = None

        # ==============================
        # Fetch Videos
        # ==============================
        while True:
            playlist_request = youtube.playlistItems().list(
                part="snippet",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            playlist_response = playlist_request.execute()

            for item in playlist_response["items"]:
                videos.append({
                    "video_id": item["snippet"]["resourceId"]["videoId"],
                    "title": item["snippet"]["title"]
                })

            next_page_token = playlist_response.get("nextPageToken")

            if not next_page_token:
                break

        # ==============================
        # Get Video Statistics
        # ==============================
        video_ids = [video["video_id"] for video in videos]

        stats_request = youtube.videos().list(
            part="statistics",
            id=",".join(video_ids)
        )
        stats_response = stats_request.execute()

        stats = []
        for i, item in enumerate(stats_response["items"]):
            stats.append({
                "Title": videos[i]["title"],
                "Views": int(item["statistics"].get("viewCount", 0)),
                "Likes": int(item["statistics"].get("likeCount", 0)),
                "Comments": int(item["statistics"].get("commentCount", 0))
            })

        df = pd.DataFrame(stats)

        st.subheader("📊 Top 10 Videos by Views")

        top_videos = df.sort_values(by="Views", ascending=False).head(10)

        fig, ax = plt.subplots()
        ax.barh(top_videos["Title"], top_videos["Views"])
        ax.invert_yaxis()
        st.pyplot(fig)

        st.subheader("📈 Engagement Comparison")

        fig2, ax2 = plt.subplots()
        ax2.plot(df["Views"], label="Views")
        ax2.plot(df["Likes"], label="Likes")
        ax2.plot(df["Comments"], label="Comments")
        ax2.legend()
        st.pyplot(fig2)

        st.subheader("📋 Raw Data")
        st.dataframe(df)