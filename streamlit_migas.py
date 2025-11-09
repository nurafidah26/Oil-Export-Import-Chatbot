import streamlit as st
import pandas as pd
from google import genai

# --- UI Dasar ---
st.title("📊 Chatbot Analisis Ekspor-Impor Migas")
st.caption("Semoga chatbot ini membantu menjawab pertanyaan Anda")

# Sidebar API Key
with st.sidebar:
    st.subheader("🔑 Google API Key")
    google_api_key = st.text_input("Masukkan API Key", type="password")
    st.markdown("Dapatkan kunci di [Google AI Studio](https://aistudio.google.com/app/apikey)")

if not google_api_key:
    st.info("Masukkan API key untuk melanjutkan.", icon="🔐")
    st.stop()

# Upload file CSV
uploaded_file = st.file_uploader("📂 Upload file CSV data migas", type=["csv"])

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file, skip_blank_lines=True)
        df = df[df["Tahun"].apply(lambda x: str(x).isdigit())].copy()
        df["Tahun"] = df["Tahun"].astype(int)
        for col in df.columns:
            if col != "Tahun":
                df[col] = df[col].astype(str).str.replace(",", "")
                df[col] = pd.to_numeric(df[col], errors="coerce")

        st.success("✅ Data berhasil dimuat!")
        st.dataframe(df.head())

        # Inisialisasi Gemini Client
        client = genai.Client(api_key=google_api_key)

        st.markdown("### 💬 Tanyakan sesuatu tentang data")
        user_query = st.chat_input("Contoh: Tahun berapa ekspor migas tertinggi?")

        if user_query:
            # Ambil sebagian data agar tidak terlalu panjang
            sample_data = df.head(20).to_csv(index=False)
            prompt = f"""
            Berikut adalah sebagian data ekspor dan impor migas Indonesia:

            {sample_data}

            Pertanyaan pengguna: {user_query}

            Jawablah berdasarkan data di atas, dengan analisis yang ringkas dan jelas.
            """

            with st.spinner("💭 Menganalisis data dengan Gemini..."):
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt
                )

            answer = response.text if hasattr(response, "text") else str(response)

            with st.chat_message("assistant"):
                st.markdown(answer)

    except Exception as e:
        st.error(f"Terjadi kesalahan saat membaca file: {e}")
else:
    st.info("Silakan upload file CSV kamu dulu.", icon="📁")
