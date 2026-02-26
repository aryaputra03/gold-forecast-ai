import streamlit as st

st.title("Aplikasi Prediksi Sentimen")

# 1. Inisialisasi Session State
if "riwayat_pesan" not in st.session_state:
    st.session_state.riwayat_pesan = []
if "input_sementara" not in st.session_state:
    st.session_state.input_sementara = ""

# 2. Mendefinisikan Fungsi Callback
def simpan_dan_bersihkan():
    # Mengambil teks dari input pengguna
    pesan_baru = st.session_state.input_sementara
    if pesan_baru:
        # Menyimpan pesan ke riwayat
        st.session_state.riwayat_pesan.append(pesan_baru)
        # Mengosongkan kotak input untuk interaksi berikutnya
        st.session_state.input_sementara = ""

# 3. Membuat Widget dengan Callback (menggunakan on_change atau on_click)
st.text_input(
    "Masukkan teks untuk diprediksi:", 
    key="input_sementara",           # Key ini otomatis terhubung ke session_state
    on_change=simpan_dan_bersihkan   # Fungsi ini dipanggil SAAT pengguna menekan Enter
)

# 4. Menampilkan Hasil (UI Rendering)
st.write("### Riwayat Prediksi:")
for teks in st.session_state.riwayat_pesan:
    # Simulasi hasil ML
    st.write(f"- {teks} **(Sentimen: Positif)**")