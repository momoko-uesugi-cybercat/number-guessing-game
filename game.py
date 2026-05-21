"""
🎯 数字当てゲーム（Streamlit版）
1〜100のランダムな数字を7回以内に当てよう！
"""

import streamlit as st
import random

# ============================================================
# ページの基本設定
# ============================================================
st.set_page_config(
    page_title="🎯 数字当てゲーム",
    page_icon="🎯",
    layout="centered",
)

# ============================================================
# カスタムCSS（見た目をおしゃれにする）
# ============================================================
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(160deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    h1, h2, h3, p, span, label, div {
        color: #ffffff !important;
    }
    .hint-hot {
        background: rgba(239,68,68,0.15);
        border: 1px solid rgba(239,68,68,0.3);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 6px 0;
    }
    .hint-warm {
        background: rgba(251,191,36,0.15);
        border: 1px solid rgba(251,191,36,0.3);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 6px 0;
    }
    .hint-cold {
        background: rgba(56,189,248,0.15);
        border: 1px solid rgba(56,189,248,0.3);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 6px 0;
    }
    .hint-win {
        background: rgba(74,222,128,0.2);
        border: 1px solid rgba(74,222,128,0.4);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 6px 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# セッションステート（ゲームの状態を保持する）
# ============================================================
# Streamlitはボタンを押すたびにスクリプト全体が再実行されるため、
# st.session_state に変数を保存して状態を保持します。

if "answer" not in st.session_state:
    st.session_state.answer = random.randint(1, 100)

if "history" not in st.session_state:
    st.session_state.history = []  # [(推測した数, ヒントテキスト, CSSクラス), ...]

if "game_over" not in st.session_state:
    st.session_state.game_over = False

MAX_TRIES = 7  # 最大試行回数


# ============================================================
# ヒントを生成する関数
# ============================================================
def get_hint(guess: int, answer: int):
    """推測と答えの差からヒントを返す"""
    diff = abs(guess - answer)

    # 方向のヒント（大きい？小さい？）
    if guess < answer:
        direction = "⬆️ もっと大きい"
    elif guess > answer:
        direction = "⬇️ もっと小さい"
    else:
        direction = ""

    # 距離のヒント
    if diff == 0:
        return "🎉 正解！！おめでとう！", "hint-win", direction
    elif diff <= 5:
        return "🔥 すごく近い！激アツ！", "hint-hot", direction
    elif diff <= 15:
        return "🌤️ まあまあ近い！", "hint-warm", direction
    elif diff <= 30:
        return "❄️ ちょっと遠いかも…", "hint-cold", direction
    else:
        return "🥶 全然違う！めっちゃ寒い！", "hint-cold", direction


# ============================================================
# リセット関数
# ============================================================
def reset_game():
    """ゲームをリセットする"""
    st.session_state.answer = random.randint(1, 100)
    st.session_state.history = []
    st.session_state.game_over = False


# ============================================================
# UI の描画
# ============================================================
st.markdown("# 🎯 数字当てゲーム")
st.markdown("**1〜100** の数字をコンピュータが選んだよ。**7回以内** に当てよう！")

# --- 残り回数のプログレスバー ---
remaining = MAX_TRIES - len(st.session_state.history)
st.progress(remaining / MAX_TRIES, text=f"残り {remaining} 回")

# --- 入力エリア ---
if not st.session_state.game_over:
    # 2カラムで入力欄とボタンを横並びに
    col1, col2 = st.columns([3, 1])

    with col1:
        guess_input = st.number_input(
            "数字を入力してね（1〜100）",
            min_value=1,
            max_value=100,
            value=50,
            step=1,
            key="guess_input",
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)  # ボタンの位置を揃える
        guess_button = st.button("🚀 GO!", use_container_width=True)

    # --- ボタンが押されたときの処理 ---
    if guess_button:
        hint_text, hint_class, direction = get_hint(guess_input, st.session_state.answer)

        # 履歴に追加
        st.session_state.history.append((guess_input, hint_text, hint_class, direction))

        # 正解チェック
        if guess_input == st.session_state.answer:
            st.session_state.game_over = True

        # 回数切れチェック
        elif len(st.session_state.history) >= MAX_TRIES:
            st.session_state.game_over = True

        # 画面を更新（再実行）
        st.rerun()

# --- 履歴の表示 ---
if st.session_state.history:
    st.markdown("### 📋 これまでの推測")

    for i, (guess, hint_text, hint_class, direction) in enumerate(
        reversed(st.session_state.history), 1
    ):
        rank = len(st.session_state.history) - i + 1
        direction_text = f"　{direction}" if direction else ""
        st.markdown(
            f'<div class="{hint_class}">'
            f"<strong>#{rank}</strong>　👉 <strong>{guess}</strong>　→　{hint_text}{direction_text}"
            f"</div>",
            unsafe_allow_html=True,
        )

# --- ゲームオーバー画面 ---
if st.session_state.game_over:
    st.markdown("---")

    won = (
        st.session_state.history
        and st.session_state.history[-1][0] == st.session_state.answer
    )

    if won:
        tries = len(st.session_state.history)
        st.success(f"🏆 おめでとう！ **{tries}回** で正解しました！")
        st.balloons()  # 🎈 Streamlit組み込みの風船アニメーション！
    else:
        st.error(
            f"😢 残念！答えは **{st.session_state.answer}** でした。"
        )

    # リセットボタン
    st.button("🔄 もう一回遊ぶ！", on_click=reset_game, use_container_width=True)
