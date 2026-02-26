import sys
import numpy as  np
from pathlib import Path
import pandas as pd

# ------------------------------------------------------------------------
# 1. SETUP PATH (Agar bisa dijalankan langsung untuk test)
# ------------------------------------------------------------------------
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

from config.setting import DEFAULT_FORECAST_STEPS, CONFIDENCE_LEVEL, ALPHA
from src.loader import loader
from src.utils import generate_future_dates, sanitize_numpy_output

def predicted_next_days(steps: int = DEFAULT_FORECAST_STEPS, model_type: str = "sarima"):
    """
    Fungsi Utama Forecasting.
    
    Flow:
    1. Load Model (ARIMA/SARIMA).
    2. Lakukan Forecasting dalam skala LOGARITMA (karena training data di-log).
    3. Kembalikan ke skala RUPIAH ASLI (Inverse Transform / Exponential).
    4. Gabungkan dengan tanggal masa depan.
    5. Rapikan format output (Sanitize).
    """
    try:
        model = loader.get_model(model_type)
        forecast_result = model.get_forecast(steps=steps)
        predicted_log = forecast_result.predicted_mean
        conf_int_log = forecast_result.conf_int(alpha=ALPHA)

        forecast_values = np.exp(predicted_log)
        lower_bound = np.exp(conf_int_log.iloc[:, 0])
        upper_bound = np.exp(conf_int_log.iloc[:, 1])

        future_dates = generate_future_dates(steps=steps, freq='B')

        prediction_data = []

        vals_list = forecast_values.tolist()
        low_list = lower_bound.tolist()
        up_list = upper_bound.tolist()

        for i in range(len(future_dates)):
            item = {
                "date" : future_dates[i],
                "price" : vals_list[i],
                "lower_bound" : low_list[i],
                "upper_bound" : up_list[i]
            }
            prediction_data.append(item)

        response = {
            "status": "success",
            "model_used": model_type,
            "total_steps": steps,
            "confidence_level": CONFIDENCE_LEVEL,
            "data": prediction_data
        }

        return sanitize_numpy_output(response)
    
    except Exception as e:
        return {
            "status": "error", 
            "message": f"Gagal melakukan prediksi dengan model {model_type}. Error: {str(e)}"
        }

    

# ========================================================================
# AREA TEST (Jalankan file ini langsung untuk cek apakah prediksi keluar)
# ========================================================================

if __name__ == "__main__":
    print("--- MULAI TEST PREDIKSI ---")
    hasil_arima = predicted_next_days(steps=5, model_type="arima")

    if hasil_arima['status'] == "success":
        print(f"Model: {hasil_arima['model_used']}")
        print(f"Confidence Level: {hasil_arima['confidence_level']}")
        print("-" * 60)
        print(f"{'Tanggal':<15} | {'Prediksi (Rp)':<20} | {'Range (Lower - Upper)'}")
        print("-" * 60)

        for row in hasil_arima['data']:
            tgl = row['date']
            harga = f"Rp {row['price']:,.0f}"
            range_harga = f"Rp {row['lower_bound']:,.0f} - {row['upper_bound']:,.0f}"
            print(f"{tgl:<15} | {harga:<20} | {range_harga}")
        
        print("-" * 60)
        print("Test Berhasil! Data siap dikirim ke API/Dashboard.")
    else:
        print("Test Gagal:", hasil_arima['message'])

    hasil_sarima = predicted_next_days(steps=5, model_type="sarima")

    if hasil_sarima['status'] == "success":
        print(f"Model: {hasil_sarima['model_used']}")
        print(f"Confidence Level: {hasil_sarima['confidence_level']}")
        print("-" * 60)
        print(f"{'Tanggal':<15} | {'Prediksi (Rp)':<20} | {'Range (Lower - Upper)'}")
        print("-" * 60)

        for row in hasil_sarima['data']:
            tgl = row['date']
            harga = f"Rp {row['price']:,.0f}"
            range_harga = f"Rp {row['lower_bound']:,.0f} - {row['upper_bound']:,.0f}"
            print(f"{tgl:<15} | {harga:<20} | {range_harga}")
        
        print("-" * 60)
        print("Test Berhasil! Data siap dikirim ke API/Dashboard.")
    else:
        print("Test Gagal:", hasil_sarima['message'])