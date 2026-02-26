import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# 1. KONFIGURASI UMUM
# ==========================================
st.set_page_config(
    page_title="Gold Price Forecasting AI",
    page_icon="🪙",
    layout="wide"
)

API_BASE_URL = "http://localhost:8000"

# ==========================================
# 2. FUNGSI HELPER (KOMUNIKASI KE API)
# ==========================================
def fetch_api(endpoint: str):
    """Fungsi untuk melakukan HTTP GET ke API."""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("Gagal terhubung ke server API. Pastikan FastAPI (main.py) sudah berjalan!")
        return None
    
def post_api(endpoint: str, payload: dict):
    """Fungsi untuk melakukan HTTP POST ke API."""
    try:
        response = requests.post(f"{API_BASE_URL}{endpoint}", json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("Gagal terhubung ke server API. Pastikan FastAPI (main.py) sudah berjalan!")
        return None
    
# ==========================================
# 3. TAMPILAN SIDEBAR (NAVIGASI)
# ==========================================
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Pilih Menu:",
    ["Data Historis Emas", 
     "Cari & Kelola Data",
     "Prediksi Harga AI", 
     "Cek Kualitas Model",
     ]
)

st.sidebar.markdown("---")
st.sidebar.info("Aplikasi ini menggunakan model Machine Learning (ARIMA/SARIMA) untuk meramal harga emas.")

# ==========================================
# 4. HALAMAN: DATA HISTORIS
# ==========================================
if menu == "Data Historis Emas":
    st.title("Data Historis Harga Emas")
    st.write("Melihat data harga emas yang tersimpan di dalam database.")

    data = fetch_api("/prices?limit=100000")
    
    if data:
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        min_date_db = df['date'].min().date()
        max_date_db = df['date'].max().date()

        st.markdown("---")
        st.subheader("Filter Rentang Waktu")

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Pilih Tanggal Awal:",
                value=min_date_db,
                min_value=min_date_db,
                max_value=max_date_db
            )

        with col2:
            end_date = st.date_input(
                "Pilih Tanggal Akhir:",
                value=max_date_db,
                min_value=min_date_db,
                max_value=max_date_db
            )

        if start_date > end_date:
            st.error("Tanggal Awal tidak boleh lebih besar dari Tanggal Akhir. Silakan perbaiki pilihan Anda.")

        else:
            mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)
            df_filtered = df.loc[mask]

            if st.button("Tampilkan Grafik", type="primary"):
                if not df_filtered.empty:
                    with st.spinner("Merangkai visualisasi..."):
                        latest_price = df_filtered.iloc[-1]
                        st.metric(
                            label=f"Harga Terakhir (Per {latest_price['date'].strftime('%d %b %Y')})",
                            value=f"Rp {latest_price['price']:,.0f}"
                        )

                        st.subheader(f"Pergerakan Harga ({start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')})")
                        fig = go.Figure()

                        fig.add_trace(go.Scatter(
                            x=df_filtered['date'], 
                            y=df_filtered['price'], 
                            mode='lines', 
                            name='Harga Aktual', 
                            line=dict(color='goldenrod')))
                        
                        fig.update_layout(xaxis_title="Tanggal", yaxis_title="Harga (Rp)", template="plotly_white")
                        st.plotly_chart(fig, use_container_width=True)

                        with st.expander("Lihat Tabel"):
                            st.dataframe(df_filtered.sort_values('date', ascending=False).reset_index(drop=True))
                else:
                    st.warning("Tidak ada data emas yang ditemukan pada rentang tanggal tersebut.")
    else:
        st.error("Gagal terhubung ke database. Pastikan FastAPI sudah berjalan!")


# ==========================================
# 5. HALAMAN: KELOLA DATA (Pencarian & Input)
# ==========================================
elif menu == "Cari & Kelola Data":
    st.title("Pencarian & Kelola Data Emas")
    st.write("Cari harga emas di masa lalu atau tambahkan data harga terbaru secara manual.")

    all_data = fetch_api("/prices?limit=100000")

    min_date_db = None
    max_date_db = None

    if all_data:
        df_all = pd.DataFrame(all_data)
        if not df_all.empty:
            df_all['date'] = pd.to_datetime(df_all['date'])
            min_date_db = df_all['date'].min().date()
            max_date_db = df_all['date'].max().date()

    tab1, tab2 = st.tabs(["Cari Berdasarkan Tanggal", "Tambah Data Manual"])

    with tab1:
        st.subheader("Cari Harga Historis")

        if min_date_db and max_date_db:
            st.info(f"**Catatan:** Rentang data yang tersedia di database adalah dari **{min_date_db.strftime('%d-%m-%Y')}** sampai **{max_date_db.strftime('%d-%m-%Y')}**.")

            search_date = st.date_input("Pilih Tanggal yang ingin dicari:",
                                        value=max_date_db,
                                        min_value=min_date_db,
                                        max_value=max_date_db)

        if st.button("Cari Harga", key='btn_cari'):
            with st.spinner("Mencari data ke database..."):
                result = fetch_api(f"/prices/{search_date.strftime('%Y-%m-%d')}")
                if result:
                    st.success("Data berhasil ditemukan!")
                    st.metric(label=f"Harga Emas pada{result['date']}", value=f"Rp {result['price']:,.0f}")
                else:
                    st.warning(f"Data tidak ditemukan. Mungkin tanggal tersebut adalah hari libur (pasar tutup).")
        else:
            st.warning("Sedang memuat data batas tanggal dari database...")
    
    with tab2:
        st.subheader("Input Data Harga Baru")
        st.info("Fitur ini akan menyimpan data langsung ke dalam Database (Supabase) secara permanen.")

        new_date = st.date_input("Tanggal:", key="input_date")
        new_price = st.number_input("Harga Emas (Rp):", min_value=0.0, step=1000.0, format="%.2f")

        if st.button("Simpan ke Database", type="primary"):
            with st.spinner("Menyimpan data..."):
                payload = {
                    "date": new_date.strftime("%Y-%m-%d"),
                    "price": float(new_price)
                }

                save_result = post_api("/prices", payload)

                if save_result:
                    st.success(f"Berhasil! Data tanggal {save_result['date']} dengan harga Rp {save_result['price']:,.0f} telah ditambahkan ke database.")


# ==========================================
# 6. HALAMAN: PREDIKSI HARGA AI
# ==========================================
elif menu == "Prediksi Harga AI":
    st.title("Mesin Peramal Harga Emas")
    st.write("Gunakan kecerdasan buatan untuk melihat estimasi harga di masa depan.")

    col1, col2 = st.columns(2)
    with col1:
        selected_model = st.selectbox("Pilih Model AI:", ["arima", "sarima"], index=1)
    with col2:
        steps_ahead = st.slider("Prediksi untuk beberapa hari ke depan?", min_value=1, max_value=365, value=30)
    
    if st.button("Jalankan Prediksi"):
        with st.spinner("AI sedang menghitung..."):
            payload = {
                "steps" : steps_ahead,
                "model_type" : selected_model
            }
            result = post_api("/predict", payload)
            if result and result.get("status") == "success":
                # Tambahan: Menampilkan informasi model & confidence level dari backend
                conf_level = result.get('confidence_level', 0.95) * 100
                st.success(f"Prediksi berhasil dibuat dalam {result.get('execution_time_ms', 0):.2f} ms! (Tingkat Keyakinan: {conf_level}%)")

                pred_data = result["data"]
                df_pred = pd.DataFrame(pred_data)
                df_pred['date'] = pd.to_datetime(df_pred['date'])

                fig = go.Figure()

                # PERBAIKAN 1: y menggunakan 'price', bukan 'predicted_price'
                # PERBAIKAN 2: mode menggunakan 'lines+markers'
                fig.add_trace(go.Scatter(
                    x=df_pred['date'], y=df_pred['price'],
                    mode='lines+markers', name='Harga Prediksi', line=dict(color='blue')
                ))

                fig.add_trace(go.Scatter(
                    x=df_pred['date'].tolist() + df_pred['date'].tolist()[::-1],
                    y=df_pred['upper_bound'].tolist() + df_pred['lower_bound'].tolist()[::-1],
                    fill='toself',
                    fillcolor='rgba(0, 0, 255, 0.2)',
                    line=dict(color='rgba(255,255,255,0)'),
                    name='Rentang Toleransi (Batas Atas & Bawah)'
                ))

                fig.update_layout(title=f"Hasil Forecasting ({selected_model.upper()})", xaxis_title="Tanggal", yaxis_title="Harga (Rp)", template="plotly_white")
                st.plotly_chart(fig, use_container_width=True)

                st.write("**Detail Angka Prediksi:**")
                st.dataframe(df_pred)

# ==========================================
# 7. HALAMAN: CEK KUALITAS MODEL
# ==========================================
elif menu == "Cek Kualitas Model":
    st.title("Spesifikasi & Kualitas Model AI")
    st.write("Di sini Anda bisa melihat metrik evaluasi model (Nilai Rapor AI) untuk memastikan kelayakannya.")

    info_model = st.selectbox("Pilih Model untuk dicek:", ["arima", "sarima"])

    if st.button("Lihat Rapor Model"):
        with st.spinner("Menarik data evaluasi..."):
            info = fetch_api(f"/model-info/{info_model}")

            if info:
                st.markdown(f"### Model: {info['model_type'].upper()}")
                st.metric(
                    label="Tingkat Error Rata-rata (MAPE)",
                    value=f"{info['mape']}%",
                    delta="-Semakin Kecil Semakin Bagus",
                    delta_color="inverse"
                )
                st.success(f"Status Model: **{info['interpretation']}**")

                with st.expander("Lihat Detail Statistik (Untuk Data Scientist)"):
                    st.write("Angka di bawah ini digunakan untuk perbandingan. Cari nilai yang paling kecil (paling negatif).")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("AIC (Akaike)", f"{info['aic']:.2f}")
                    c2.metric("BIC (Bayesian)", f"{info['bic']:.2f}")
                    c3.metric("HQIC", f"{info['hqic']:.2f}")

                    st.caption(f"Jumlah baris data yang dipelajari: {info['n_observations']} baris")