import time
import webbrowser
import streamlit as st


video_url = "https://www.youtube.com/watch?v=anW8oqvar3Q"
interval = 600

def video_player():

    if "video_start" not in st.session_state:
        st.session_state.video_start = time.monotonic()

    if "video_opened" not in st.session_state:
        st.session_state.video_opened = False

    if "video_open_error" not in st.session_state:
        st.session_state.video_open_error = False

    @st.fragment(run_every="2s")
    def check_video():
        elapsed_time = time.monotonic() - st.session_state.video_start

        if elapsed_time >= interval and not st.session_state.video_opened:
            st.session_state.video_opened = True
            if not webbrowser.open_new_tab(f"{video_url}&autoplay=1"):
                st.session_state.video_open_error = True

        if st.session_state.video_open_error:
            st.error("Could not open the video in a new browser tab.")

    check_video()

        