import httpx._models as _httpx_models

def _patched_normalize_header_value(value, encoding=None):
    if isinstance(value, bytes):
        return value
    if not isinstance(value, str):
        raise TypeError(f"Header value must be str or bytes, not {type(value)}")
    return value.encode(encoding or "utf-8")

_httpx_models._normalize_header_value = _patched_normalize_header_value

import streamlit as st
from google import genai
from google.genai import types

# ── 페이지 제목 ──────────────────────────────────────────
st.title("딸깍 스터디 AI 챗봇 🤖")

# ── API 키 확인 ───────────────────────────────────────────
# secrets.toml 파일에 키가 없으면 친절한 안내를 보여주고 멈춥니다.
if "GEMINI_API_KEY" not in st.secrets:
    st.error(
        "⚠️ Gemini API 키가 없어요!\n\n"
        "`.streamlit/secrets.toml` 파일을 열고 아래처럼 키를 넣어주세요:\n\n"
        "```\nGEMINI_API_KEY = \"여기에_실제_키_입력\"\n```"
    )
    st.stop()

# ── 대화 기록 초기화 ──────────────────────────────────────
# st.session_state: 페이지를 새로 불러와도 데이터가 유지되는 저장소입니다.
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── 지금까지 나눈 대화를 화면에 표시 ─────────────────────
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ── 사용자 입력 받기 ──────────────────────────────────────
if prompt := st.chat_input("메시지를 입력하세요..."):

    # 사용자 말풍선 표시 & 기록 저장
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner("생각 중..."):
            try:
                client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

                # 이전 대화 기록 전체를 Gemini 형식으로 변환합니다.
                # 덕분에 앞에서 한 말을 기억하고 이어서 대화할 수 있어요.
                contents = [
                    types.Content(
                        role="user" if msg["role"] == "user" else "model",
                        parts=[types.Part(text=msg["content"])]
                    )
                    for msg in st.session_state.messages
                ]

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=contents,
                )

                answer = response.text
                st.markdown(answer)

                # AI 답변도 기록에 저장
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except Exception as e:
                import traceback
                st.error(f"오류가 발생했어요 😥\n\n{traceback.format_exc()}")
