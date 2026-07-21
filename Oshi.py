import os
import datetime
import streamlit as st
from google import genai

# -----------------------------
# ページ設定
# -----------------------------
st.set_page_config(
    page_title="AI推し紹介カード",
    page_icon="💜",
    layout="wide"
)

# -----------------------------
# デザイン
# -----------------------------
st.markdown("""
<style>

.stApp{
    background:#F6EEFF;
}

h1{
    color:#9B59B6;
    text-align:center;
}

.stButton>button{
    background:#D8B4FE;
    color:black;
    border-radius:12px;
    border:none;
    font-weight:bold;
}

.stButton>button:hover{
    background:#C084FC;
    color:white;
}

div[data-testid="stForm"]{
    background:white;
    padding:20px;
    border-radius:20px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# APIキー
# -----------------------------
api_key = None

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    st.error("APIキーが設定されていません。")
    st.stop()

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash"

# -----------------------------
# タイトル
# -----------------------------
st.title("💜 AI推し紹介カード")

st.write("質問に答えて、自分だけの推し紹介カードを作ろう！")

# -----------------------------
# Session State
# -----------------------------
if "step" not in st.session_state:
    st.session_state.step = 0

if "data" not in st.session_state:
    st.session_state.data = {}

if "intro" not in st.session_state:
    st.session_state.intro = ""

if "cards" not in st.session_state:
    st.session_state.cards = []

# -----------------------------
# 画像アップロード
# -----------------------------
image = st.file_uploader(
    "推しの画像をアップロードしてください",
    type=["jpg", "jpeg", "png"]
)

image_data = image.getvalue() if image is not None else None

# -----------------------------
# 質問
# -----------------------------
questions = [
    ("name", "推しの名前を教えてください"),
    ("group", "グループ名を教えてください"),
    ("song", "好きな曲は？"),
    ("point", "推しの好きなところは？")
]

# -----------------------------
# 質問画面
# -----------------------------
if st.session_state.step < len(questions):

    key, question = questions[st.session_state.step]

    st.subheader(f"💜 {question}")

    answer = st.text_input(
        "回答",
        key=f"input_{st.session_state.step}"
    )

    if st.button("次へ"):

        if answer != "":

            st.session_state.data[key] = answer

            st.session_state.step += 1

            st.rerun()

else:

    data = st.session_state.data

    # -----------------------------
    # 最後の入力
    # -----------------------------
    st.markdown("---")
    st.subheader("もう少しだけ教えてください！")

    age = st.slider(
        "年齢",
        0,
        100,
        20
    )

    birthday = st.date_input(
        "誕生日",
        value=datetime.date(2000,1,1)
    )

    card_color = st.color_picker(
        "カードの背景色を選んでください",
        "#D8B4FE"
    )

    if st.button("💜 カードを作成"):

        prompt=f"""
以下の情報をもとに推し紹介文を100文字程度で作成してください。

名前：{data['name']}
グループ：{data['group']}
年齢：{age}
誕生日：{birthday}
好きな曲：{data['song']}
好きなところ：{data['point']}

親しみやすい文章で紹介してください。
"""

        try:

            response=client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            st.session_state.intro=response.text

        except Exception:

            st.session_state.intro="現在AIが混み合っています。時間をおいてもう一度お試しください。"

        st.success("✨カード完成！")

        card={

            "image":image_data,

            "name":data["name"],

            "group":data["group"],

            "age":age,

            "birthday":birthday.strftime("%Y/%m/%d"),

            "song":data["song"],

            "point":data["point"],

            "intro":st.session_state.intro,

            "card_color":card_color

        }

        st.session_state.data["card"]=card

    # -----------------------------
    # カード表示
    # -----------------------------
    if "card" in st.session_state.data:

        card=st.session_state.data["card"]

        st.markdown("---")

        col1,col2=st.columns([1,2])

        with col1:

            if card["image"] is not None:

                st.image(card["image"],width=240)

        with col2:

            st.markdown(f"""
<div style="
background:{card['card_color']}33;
border:3px solid {card['card_color']};
padding:20px;
border-radius:20px;
box-shadow:3px 3px 12px rgba(0,0,0,0.15);
">

<h2 style="color:#7E22CE;">
💜 {card['name']}
</h2>

<p><b>🌸 グループ：</b>{card['group']}</p>

<p><b>🎂 年齢：</b>{card['age']}歳</p>

<p><b>🎉 誕生日：</b>{card['birthday']}</p>

<p><b>🎵 好きな曲：</b>{card['song']}</p>

<p><b>✨ 好きなところ：</b>{card['point']}</p>

<hr>

<h4>AI紹介</h4>

<p>{card['intro']}</p>

</div>
""",unsafe_allow_html=True)

        colA,colB=st.columns(2)

        with colA:

            if st.button("カードを保存"):

                st.session_state.cards.append(card)

                st.success("カードを保存しました！")

        with colB:

            if st.button("もう一度作る"):

                st.session_state.step=0

                st.session_state.data={}

                st.session_state.intro=""

                st.rerun()

# -----------------------------
# 保存したカード一覧
# -----------------------------
st.markdown("---")
st.header("保存したカード")

if len(st.session_state.cards) == 0:

    st.info("まだカードは保存されていません。")

else:

    for i, card in enumerate(st.session_state.cards):

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns([1,2])

        with col1:

            if card["image"] is not None:

                st.image(
                    card["image"],
                    width=230
                )

        with col2:

            st.markdown(f"""
<div style="
background:{card['card_color']}33;
border:3px solid {card['card_color']};
padding:20px;
border-radius:20px;
box-shadow:3px 3px 12px rgba(0,0,0,0.15);
">

<h2 style="color:#7E22CE;">
💜 {card['name']}
</h2>

<p><b>🌸 グループ：</b>{card['group']}</p>

<p><b>🎂 年齢：</b>{card['age']}歳</p>

<p><b>🎉 誕生日：</b>{card['birthday']}</p>

<p><b>🎵 好きな曲：</b>{card['song']}</p>

<p><b>✨ 好きなところ：</b>{card['point']}</p>

<hr>

<h4>AI紹介</h4>

<p>{card['intro']}</p>

</div>
""", unsafe_allow_html=True)

        colA, colB = st.columns([1,1])

        with colA:

            if st.button(
                "このカードを削除",
                key=f"delete_{i}"
            ):

                st.session_state.cards.pop(i)

                st.rerun()

        st.markdown("---")

# -----------------------------
# 全削除
# -----------------------------
if len(st.session_state.cards) > 0:

    if st.button("保存したカードをすべて削除"):

        st.session_state.cards = []

        st.success("保存したカードを削除しました")

        st.rerun()