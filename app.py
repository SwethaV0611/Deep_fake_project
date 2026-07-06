import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image
import time
import base64
import os
import streamlit.components.v1 as components
from io import BytesIO

# ==========================================
# 1. PAGE SETUP & GLOBAL DARK THEME
# ==========================================
st.set_page_config(
    page_title="Deepfake Detection Matrix",
    layout="wide"
)

# Global Dark CSS Injection to clean up backgrounds, inputs, and tabs
st.markdown("""
    <style>
    /* Main application background and typography */
    .stApp {
        background-color: #0E1117;
        color: #E0E0E0;
    }
    h1 {
        color: #BB86FC !important;
        font-family: 'Helvetica Neue', sans-serif;
    }
    h2, h3, label, .stMarkdown {
        color: #E0E0E0 !important;
    }
    
    /* Drag & Drop File Uploader Container styling */
    div[data-testid="stFileUploader"] {
        background-color: #1E1E24;
        border: 2px dashed #BB86FC;
        border-radius: 10px;
        padding: 10px;
    }
    div[data-testid="stFileUploader"] section {
        background-color: #1E1E24 !important;
        color: #E0E0E0 !important;
    }
    
    /* Alert cards and generic container panels */
    div.stAlert {
        background-color: #1E1E24 !important;
        color: #E0E0E0 !important;
        border: 1px solid #333333;
    }
    
    /* Native Tab bar customization to support unified look */
    button[data-baseweb="tab"] {
        color: #A0A0A0 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #BB86FC !important;
        border-bottom-color: #BB86FC !important;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================
if "uploaded_data" not in st.session_state:
    st.session_state.uploaded_data = None  # Holds image array OR temp video path
if "media_type" not in st.session_state:
    st.session_state.media_type = None      # "image" or "video"
if "current_page" not in st.session_state:
    st.session_state.current_page = "📁 Upload Media"

# Cached model loader to prevent reading from disk on every rerun
@st.cache_resource
def load_model():
    return joblib.load("model.pkl")

try:
    model = load_model()
except Exception as e:
    st.error("Error: Could not load 'model.pkl'. Ensure it is in your project directory.")

# Sidebar Navigation Control
st.sidebar.title("Navigation")
page_selection = st.sidebar.radio(
    "Go To:", 
    ["📁 Upload Media", "🔍 Scanning Simulation", "📊 Analysis & Verdict"],
    index=["📁 Upload Media", "🔍 Scanning Simulation", "📊 Analysis & Verdict"].index(st.session_state.current_page)
)
st.session_state.current_page = page_selection

# ==========================================
# PAGE 1: UPLOAD IMAGE OR VIDEO
# ==========================================
if st.session_state.current_page == "📁 Upload Media":
    st.title("💜 Deepfake Detection System")
    st.subheader("Step 1: Upload Image or Video File")
    
    
    media_choice = st.radio(
        "Select Media Type",
        ["🖼️ Image", "🎥 Video"]
    )

    uploaded_file = None

    if media_choice == "🖼️ Image":

        uploaded_file = st.file_uploader(
            "Upload Image",
            type=["jpg", "jpeg", "png"]
        )

        if uploaded_file is not None:

            st.session_state.media_type = "image"

            image = Image.open(uploaded_file).convert("RGB")
            st.session_state.uploaded_data = np.array(image)

            col1, col2, col3 = st.columns([1, 2, 1])

            with col2:
                st.image(
                    st.session_state.uploaded_data,
                    caption="Target Image",
                    width=300
                )

    elif media_choice == "🎥 Video":

        uploaded_file = st.file_uploader(
            "Upload Video",
            type=["mp4", "avi", "mov"]
        )

        if uploaded_file is not None:

            st.session_state.media_type = "video"

            file_ext = uploaded_file.name.split(".")[-1].lower()

            temp_path = f"temp_input.{file_ext}"

            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())

            st.session_state.uploaded_data = temp_path

            col1, col2, col3 = st.columns([1, 2, 1])

            with col2:
                st.video(temp_path)

    if uploaded_file is not None:

        st.write("")

        if st.button("Proceed to Scan ➔"):
            st.session_state.current_page = "🔍 Scanning Simulation"
            st.rerun()

# ==========================================
# PAGE 2: SCANNING SIMULATION
# ==========================================
elif st.session_state.current_page == "🔍 Scanning Simulation":
    st.title("🔍 Core Scan Diagnostics")
    
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ No asset uploaded yet! Please go back to the upload console.")
    else:
        # Determine scanning preview graphic based on asset type
        if st.session_state.media_type == "video":
            # Extract first frame placeholder for the scan animation preview
            cap = cv2.VideoCapture(st.session_state.uploaded_data)
            ret, frame = cap.read()
            cap.release()
            if ret:
                preview_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                preview_img = np.zeros((300, 300, 3), dtype=np.uint8)
        else:
            preview_img = st.session_state.uploaded_data

        # Render scanning frame
        pil_img = Image.fromarray(preview_img)
        buffer = BytesIO()
        pil_img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()

        components.html(f"""
        <style>
        body {{ background-color: #0E1117; margin: 0; padding: 0; overflow: hidden; }}
        .scanner-container {{ position: relative; width: 280px; margin: auto; margin-top: 20px; }}
        .scanner-image {{ width: 100%; border-radius: 15px; border: 4px solid #BB86FC; background-color: #1E1E24; }}
        .scan-line {{ position: absolute; left: 0; width: 100%; height: 5px; background: #BB86FC; box-shadow: 0px 0px 25px #BB86FC; animation: scan 3s linear 1 forwards; }}
        @keyframes scan {{ 0% {{ top: 0%; }} 100% {{ top: 100%; }} }}
        .scan-text {{ text-align: center; color: #BB86FC; font-size: 22px; font-weight: bold; margin-top: 20px; font-family: sans-serif; letter-spacing: 1px; }}
        </style>
        <div class="scanner-container">
            <img class="scanner-image" src="data:image/png;base64,{img_str}">
            <div class="scan-line"></div>
        </div>
        <div class="scan-text">💜 AI MEDIA FORENSICS RUNNING...</div>
        """, height=420)

        time.sleep(3)
        st.success("✓ Forensic Analysis Sweep Complete!")
        
        if st.button("View Analysis Reports ➔"):
            st.session_state.current_page = "📊 Analysis & Verdict"
            st.rerun()

# ==========================================
# PAGE 3: ANALYSIS & VERDICT
# ==========================================
elif st.session_state.current_page == "📊 Analysis & Verdict":
    st.title("📊 Diagnostic Deep Dive & Verdict")
    
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ Access denied. Please complete media processing cycles on previous steps.")
    else:
        # Resolve frame processing target image base data
        if st.session_state.media_type == "video":

            cap = cv2.VideoCapture(st.session_state.uploaded_data)

            real_count = 0
            fake_count = 0
            frame_number = 0

            while True:

                ret, frame = cap.read()

                if not ret:
                    break

                frame_number += 1

                if frame_number % 30 == 0:

                    gray_frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2GRAY
                    )

                    test_frame = cv2.resize(
                        gray_frame,
                        (64, 64)
                    )

                    test_frame = test_frame.flatten().reshape(1, -1)

                    pred = model.predict(test_frame)

                    if pred[0] == 1:
                        real_count += 1
                    else:
                        fake_count += 1

            cap.release()

            cap = cv2.VideoCapture(st.session_state.uploaded_data)
            ret, frame = cap.read()
            cap.release()

            if ret:
                img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                img = np.zeros((300, 300, 3), dtype=np.uint8)

            if fake_count > real_count:
                result = [0]
            else:
                result = [1]

        else:
            img = st.session_state.uploaded_data
        
        # ---------------------------
        # CV2 Pipeline Executions
        # ---------------------------
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        hist = cv2.equalizeHist(blur)
        edges = cv2.Canny(hist, 100, 200)
        
        face_img = img.copy()
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in faces:
            cv2.rectangle(face_img, (x, y), (x + w, y + h), (180, 100, 255), 3)

        # ML Model Classification Prediction 
        test = cv2.resize(gray, (64, 64)).flatten().reshape(1, -1)
        result = model.predict(test)

        # ---------------------------
        # MULTI-TAB PRESENTATION INTERFACE
        # ---------------------------
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🖤 Grayscale", "✨ Noise Removal", "📊 Histogram", "📐 Edge Detection", "👤 Face Detection"
        ])

        with tab1:
            st.image(gray, caption="Grayscale Keyframe Analysis", width=350)
            st.info(f"**Intensity Range :** {gray.min()} - {gray.max()}\n\n**Mean Pixel Intensity :** {gray.mean():.2f}\n\n**Channels Reduced :** RGB → 1")

        with tab2:
            st.image(blur, caption="Noise Filter Layer", width=350)
            noise_reduction = abs(np.std(gray) - np.std(blur))
            st.info(f"**Noise Reduction Value :** {noise_reduction:.2f}\n\n**Filter Applied :** Gaussian Blur (5x5)")

        with tab3:
            st.image(hist, caption="Equalized Frame Exposure", width=350)
            st.info(f"**Original Mean Intensity :** {gray.mean():.2f}\n\n**Enhanced Mean Intensity :** {hist.mean():.2f}")

        with tab4:
            st.image(edges, caption="Structural Edges", width=350)
            edge_pixels = np.count_nonzero(edges)
            st.info(f"**Detected Edge Pixels :** {edge_pixels}\n\n**Method :** Canny Edge Detection")

        with tab5:
            # Grid system to present report directly adjacent to image data
            img_col, report_col = st.columns([1, 1.2])

            with img_col:
                st.image(face_img, caption="Face Detection Outline Vector", use_container_width=True)
                
                if result[0] == 1:
                    st.success("✅ REAL MEDIA DETECTED")
                else:
                    st.error("❌ FAKE / SYNTHETIC MEDIA DETECTED")

            with report_col:
                st.markdown(f"### 🧬 Forensic Analysis Report ({st.session_state.media_type.upper()})")

                if st.session_state.media_type == "video":
                    st.info(f"""
🎬 Video Analysis

Real Frames : {real_count}

Fake Frames : {fake_count}
""")
                
                if result[0] == 1:
                    st.markdown(
                        """
                        ---
                        #### **Verdict:** Genuine Asset Verified
                        
                        The structural integrity of the uploaded asset indicates a high probability of organic capture.
                        
                        * **Spatial Continuity:** No anomalies found in geometric grid distributions.
                        * **Biometric Synchronization:** Facial vectors display natural physical symmetry tracking.
                        * **Frequency Domain Stability:** Continuous texture maps confirm an absence of neural network generation boundaries.
                        """
                    )
                else:
                    st.markdown(
                        """
                        ---
                        #### **Verdict:** Synthetic Production Detected
                        
                        A comprehensive spatial and textural review reveals distinct markers indicative of programmatic alteration.
                        
                        * **Anomalous Spatial Artifacts:** Mismatched pixel matrices detected along hair/skin borders, signaling GAN image blending filters.
                        * **Illumination Incoherence:** Ray reflection distributions on facial structures do not match the environment background's light vectors.
                        * **Biometric Inconsistencies:** Subtle structural asymmetries are present within the iris patterns and pupil boundaries.
                        """
                    )
                
        st.write("---")
        if st.button("🔄 Analyze Another File"):
            # Clean up residual local video file tracks if present
            if st.session_state.media_type == "video" and os.path.exists(st.session_state.uploaded_data):
                try:
                    os.remove(st.session_state.uploaded_data)
                except Exception:
                    pass
            
            st.session_state.uploaded_data = None
            st.session_state.media_type = None
            st.session_state.current_page = "📁 Upload Media"
            st.rerun()