import streamlit as st
from audio_recorder_streamlit import audio_recorder
from google import genai
from gtts import gTTS

st.set_page_config(page_title="AI Music Coach Studio", page_icon="🎼", layout="wide")

st.markdown(
    """
<style>
.stApp{background:radial-gradient(circle at 15% 20%,#2b194d 0%,#14102b 45%,#090814 100%);color:#f8f9fa}
[data-testid='stSidebar']{background:rgba(16,13,38,0.88);border-right:1px solid rgba(255,117,140,0.25)}
.banner{background:linear-gradient(135deg,rgba(255,117,140,0.18),rgba(161,140,209,0.18));border:1px solid rgba(255,255,255,0.15);border-radius:20px;padding:18px;text-align:center;margin-bottom:24px}
.title{background:linear-gradient(90deg,#ff758c,#ff9a9e,#a18cd1);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:2.3rem;font-weight:900;margin:0}
.card{background:rgba(255,255,255,0.05);border-radius:18px;padding:20px;border:1px solid rgba(255,255,255,0.14);margin-bottom:18px}
.sol{background:rgba(15,12,41,0.75);border-left:4px solid #ff758c;padding:12px;border-radius:10px;margin:12px 0;color:#ffd1dc}
[data-testid='stImage'] img{border-radius:12px;border:2px solid #ff758c;background:#fff;padding:4px}
label,p,li,h1,h2,h3,h4{color:#f8fafc!important}
</style>
""",
    unsafe_allow_html=True,
)

if "coach_report" not in st.session_state:
    st.session_state["coach_report"] = ""
if "coach_audio" not in st.session_state:
    st.session_state["coach_audio"] = None

st.markdown(
    '<div class="banner"><div class="title">🎼 AI MUSIC COACH STUDIO 🎹</div><p>🎵 Bắt tông giai điệu • Hòa âm Guitar – Piano – Violin • Chỉnh sửa thanh nhạc AI 🎻</p></div>',
    unsafe_allow_html=True,
)

SONGS = {
    "1. Giấc Mơ Trưa (Thùy Chi)": (
        "song_1",
        ("C", "G", "Am", "Em", "F", "C", "F", "G"),
        "canon",
        "Em nằm em nhớ... một ngày trong veo...",
        "Em (Mi) nằm (Sol) em (La) nhớ (Đố)... một (La) ngày (Sol) trong (Mi) veo (Sol)...",
        "Giọng nhẹ như hơi thở, giữ cột hơi ổn định cuối câu.",
    ),
    "2. Xe Đạp (Thùy Chi ft. M4U)": (
        "song_2",
        ("C", "G", "Am", "Em", "F", "C", "F", "G"),
        "canon",
        "Dường như nắng đã làm má em thêm hồng...",
        "Dường (Mi) như (Sol) nắng (La) đã (Sol) làm (Mi) má (Rê) em (Mi) thêm (Sol) hồng (Đồ)...",
        "Nhịp tươi sáng, lấy hơi nhanh giữa các câu.",
    ),
    "3. Nơi Này Có Anh (Sơn Tùng M-TP)": (
        "song_3",
        ("C", "G", "Am", "F"),
        "ballad",
        "Em là ai từ đâu bước đến nơi đây...",
        "Em (Sol) là (Mi) ai (Sol) từ (Mi) đâu (Sol) bước (La) đến (Sol) nơi (Mi) đây (Rê)...",
        "Hát nảy chữ, ngắt nhịp gọn gàng.",
    ),
    "4. Hơn Cả Yêu (Đức Phúc)": (
        "song_4",
        ("C", "G", "Am", "F"),
        "ballad",
        "Em hay hỏi anh rằng anh yêu em nhiều không...",
"Em (Đồ) hay (Rê) hỏi (Mi) anh (Sol) rằng (Mi) anh (Rê) yêu (Mi) em (Sol) nhiều (La) không (Sol)...",
        "Mở rộng khẩu hình dọc ở điệp khúc.",
    ),
    "5. Tháng Tư Là Lời Nói Dối Của Em (Hà Anh Tuấn)": (
        "song_5",
        ("C", "G", "Am", "F"),
        "ballad",
        "Mùa xuân có em như chưa bắt đầu...",
        "Mùa (Mi) xuân (Sol) có (La) em (Sol) như (Mi) chưa (Rê) bắt (Mi) đầu (Đồ)...",
        "Hát tự sự như kể chuyện, nhấn rõ phụ âm đầu.",
    ),
    "6. Bông Hoa Đẹp Nhất (Quân A.P)": (
        "song_6",
        ("Am", "F", "C", "G"),
        "pop",
        "Nếu một mai anh không còn...",
        "Nếu (La) một (Sol) mai (Mi) anh (Rê) không (Đồ) còn (Rê)...",
        "Kiểm soát độ rung cuối câu, tránh gằn cổ.",
    ),
    "7. Nàng Thơ (Hoàng Dũng)": (
        "song_7",
        ("C", "G", "Am", "F"),
        "ballad",
        "Em, ngày em đánh rơi nụ cười vào anh...",
        "Em (Sol), ngày (Mi) em (Sol) đánh (La) rơi (Sol) nụ (Mi) cười (Rê) vào (Đồ) anh (Rê)...",
        "Chuyển giọng pha mượt mà ở cao trào.",
    ),
    "8. Cắt Đôi Nỗi Sầu (Tăng Duy Tân)": (
        "song_8",
        ("Am", "F", "C", "G"),
        "pop",
        "Cắt đôi nỗi sầu, anh buông tay cắt đôi nỗi sầu...",
        "Cắt (La) đôi (La) nỗi (Sol) sầu (La)... anh (Mi) buông (Sol) tay (La) cắt (Đố) đôi (Si) nỗi (La) sầu...",
        "Bám chắc phách mạnh, hát dứt khoát.",
    ),
}

with st.sidebar:
    st.markdown("### 🎛️ BẢNG ĐIỀU KHIỂN STUDIO")
    api_key = st.text_input("🔑 1. Dán Gemini API Key:", type="password").strip()
    st.markdown("---")
    song_choice = st.selectbox("🎶 2. Chọn ca khúc (8 bài):", list(SONGS.keys()))
    instrument = st.radio("🎸 3. Nhạc cụ hòa âm:", ("Guitar", "Piano", "Violin"))

sid, chords, prog, lyrics, solfege, tips = SONGS[song_choice]
col1, col2 = st.columns((1.3, 1))

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader(f"🎼 Khuông Nhạc & Hợp Âm {instrument}")
    st.markdown(f"**🎤 Lời ca khúc:** *{lyrics}*")
    st.markdown(f'<div class="sol">🎵 <b>Ký âm nốt chuẩn:</b> {solfege}</div>', unsafe_allow_html=True)
    st.caption(f"💡 **Kỹ thuật:** {tips}")
    for i in range(0, len(chords), 4):
        row = chords[i : i + 4]
        cols = st.columns(4)
        for idx, c in enumerate(row):
            with cols[idx]:
                st.image(f"assets/chords/{instrument.lower()}_{c}.png", width="stretch")
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🎤 Nghe AI hát mẫu:**")
        st.audio(f"assets/audio/vocal_{sid}.wav")
    with c2:
        st.markdown(f"**🎹 Nghe hợp âm {instrument}:**")
        st.audio(f"assets/audio/{instrument.lower()}_{prog}.wav")
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🎙️ Phòng Thu Âm & AI Phân Tích")
    audio_bytes = audio_recorder(text="Nhấn để hát", recording_color="#ff4b6e", neutral_color="#a18cd1")
    if audio_bytes:
        st.audio(audio_bytes, format="audio/wav")
        if st.button("✨ Chấm điểm & Sửa lỗi giọng hát", type="primary", width="stretch"):
            if not api_key:
                st.error("⚠️ Chưa dán Gemini API Key ở cột trái!")
            else:
                with st.spinner("🎧 AI Coach đang lắng nghe..."):
                    try:
                        with open("user_vocal.wav", "wb") as f:
                            f.write(audio_bytes)
                        client = genai.Client(api_key=api_key)
                        f_up = client.files.upload(file="user_vocal.wav")
                        prompt = (
                            f"Bạn là giảng viên thanh nhạc và nhạc công {instrument}. "
                            f"Học viên hát bài {song_choice}, hợp âm {chords}, nốt chuẩn {solfege}. "
                            f"Nhận xét 4 phần: 1. Điểm mạnh. 2. Chỗ chênh nốt/hụt hơi. "
                            f"3. Cách sửa lấy hơi/khẩu hình. 4. Cách đệm {instrument} đơn giản."
                        )
                        res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=[f_up, prompt])
                        report_text = res.text or "AI chưa trả về nội dung nhận xét."
                        st.session_state["coach_report"] = report_text
                        st.session_state["coach_audio"] = None
                        try:
                            clean_text = report_text.replace("*", "").replace("#", "")
                            tts = gTTS(text=clean_text, lang="vi")
                            tts.save("coach_reply.mp3")
                            st.session_state["coach_audio"] = "coach_reply.mp3"
                        except Exception as tts_err:
                            st.warning(f"Đã có nhận xét chữ, nhưng chưa tạo được giọng đọc: {tts_err}")
                    except Exception as e:
                        st.error(f"Lỗi AI: {e}")

    if st.session_state["coach_report"]:
        st.markdown("### 📋 Báo Cáo Từ Coach")
        st.markdown(st.session_state["coach_report"])
        if st.session_state["coach_audio"]:
            st.audio(st.session_state["coach_audio"])

    st.markdown("</div>", unsafe_allow_html=True)