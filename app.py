import streamlit as st
import pandas as pd

# 1. ページ基本設定（スマホ向けレイアウト）
st.set_page_config(page_title="成分からゼーゲル計算", layout="centered")
st.title("🧪 成分分析 ➔ ゼーゲル計算アプリ")
st.write("各酸化物の割合（重量%など）を入力すると、即座にゼーゲル式を計算します。")

# 各酸化物の分子量データ
MOLECULAR_WEIGHTS = {
    'SiO2': 60.08, 'Al2O3': 101.96, 'Fe2O3': 159.69, 'TiO2': 79.87,
    'CaO': 56.08, 'MgO': 40.30, 'K2O': 94.20, 'Na2O': 61.98
}

st.header("1. 分析値（重量%）の入力")

# スマホ画面で見やすくなるよう、2列に分けて入力欄を配置
col1, col2 = st.columns(2)

input_values = {}

with col1:
    st.subheader("🔹 塩基類 (アルカリ)")
    input_values['K2O']  = st.number_input("K₂O (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['Na2O'] = st.number_input("Na₂O (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['CaO']  = st.number_input("CaO (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['MgO']  = st.number_input("MgO (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")

with col2:
    st.subheader("🔸 酸性・中性・微量")
    input_values['Al2O3'] = st.number_input("Al₂O₃ (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['SiO2']  = st.number_input("SiO₂ (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['Fe2O3'] = st.number_input("Fe₂O₃ (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")
    input_values['TiO2']  = st.number_input("TiO₂ (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, format="%.2f")

# 入力値の合計を計算
total_input = sum(input_values.values())
st.info(f"📊 入力成分の合計値: `{total_input:.2f} %` （※ 合計が100%になっていなくても自動計算されます）")

# 2. 計算処理
if total_input > 0:
    st.markdown("---")
    st.header("2. ゼーゲル式 計算結果")
    
    # 各酸化物のモル数を計算 (モル数 = 重量% / 分子量)
    moles = {}
    for oxide, weight in input_values.items():
        moles[oxide] = weight / MOLECULAR_WEIGHTS[oxide]
        
    # アルカリ金属・アルカリ土類（塩基類）のモル数合計を算出
    alkali_sum = moles['CaO'] + moles['MgO'] + moles['K2O'] + moles['Na2O']
    
    if alkali_sum > 0:
        # 塩基類の合計が 1.0 になるよう正規化
        seger = {oxide: mole / alkali_sum for oxide, mole in moles.items()}
        kna2o = seger['K2O'] + seger['Na2O']
        
        # 3. 結果表示（見やすい3列カード表示）
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric(label="塩基類 (RO・R₂O)", value="1.000 (固定)")
            st.caption(f"・KNa₂O: **{kna2o:.4f}**")
            st.caption(f"・CaO: **{seger['CaO']:.4f}**")
            st.caption(f"・MgO: **{seger['MgO']:.4f}**")
        with m2:
            st.metric(label="中性類 (R₂O₃)", value=f"{seger['Al2O3']:.4f}")
            st.caption(f"・Al₂O₃: **{seger['Al2O3']:.4f}**")
        with m3:
            st.metric(label="酸性類 (RO₂)", value=f"{seger['SiO2']:.4f}")
            st.caption(f"・SiO₂: **{seger['SiO2']:.4f}**")
            
        # 微量成分
        st.markdown(f"**【着色・微量成分】** Fe₂O₃: `{seger['Fe2O3']:.4f}` | TiO₂: `{seger['TiO2']:.4f}`")
        
        # 釉調のヒント（シリカアルミナ比）
        if seger['Al2O3'] > 0:
            sa_ratio = seger['SiO2'] / seger['Al2O3']
            st.info(f"💡 **SiO₂ / Al₂O₃ 比率:** `{sa_ratio:.2f}`")
            
            # 簡易判定機能（一般的な光沢・マットの傾向）
            if sa_ratio > 10:
                st.caption("✨ 傾向: シリカ比が高いため、高火度では光沢が出やすいか、未失透になりやすい傾向です。")
            elif sa_ratio < 5:
                st.caption("🌫️ 傾向: アルミナ比が比較的高いため、マット（艶消し）化しやすい傾向です。")
    else:
        st.warning("⚠️ アルカリ成分（CaO, MgO, K2O, Na2O）のいずれかを入力してください。これらが0の場合、ゼーゲル式に正規化できません。")
else:
    st.info("👆 上記の欄に成分の数値を入力すると、ここにリアルタイムで結果が表示されます。")
