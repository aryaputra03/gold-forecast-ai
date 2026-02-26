import pickle
import sys
import os
from pathlib import Path
import numpy as np

# ------------------------------------------------------------------------
# 1. SETUP PATH SYSTEM
# Trik ini memastikan Python bisa menemukan folder 'config' 
# meskipun script dijalankan dari dalam folder 'src'
# ------------------------------------------------------------------------

current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

try:
    from config.setting import MODEL_PATHS
except ImportError:
    raise ImportError("Gagal mengimport settings. Pastikan file config/settings.py ada dan struktur folder benar.")

# ------------------------------------------------------------------------
# 2. CLASS MODEL LOADER
# ------------------------------------------------------------------------
class ModelLoader:
    """
    Class ini bertugas untuk memuat file binary model (.pkl) dari disk ke RAM.
    Menggunakan pola Singleton agar model hanya diload satu kali.
    """

    def __init__(self):
        self._loaded_models = {
            "arima" : None,
            "sarima" : None
        }

    def get_model(self, model_type: str):
        """
        Fungsi utama untuk mengambil model.
        
        Args:
            model_type (str): Jenis model ('arima' atau 'sarima')
            
        Returns:
            Object model statsmodels yang sudah dilatih.
        """
        model_type = model_type.lower()
        if model_type not in MODEL_PATHS:
            raise ValueError(f"Tipe model '{model_type}' tidak dikenal. Pilihan: {list(MODEL_PATHS.keys())}")
    
        if self._loaded_models[model_type] is not None:
            return self._loaded_models[model_type]
        
        return self._load_from_disk(model_type)
    
    def _load_from_disk(self, model_type: str):
        """
        Internal function untuk membaca file fisik .pkl
        """
        path = MODEL_PATHS[model_type]
        print(f"System: Sedang memuat model {model_type.upper()} dari {path}...")

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"CRITICAL ERROR: File model tidak ditemukan di {path}.\n"
                f"Pastikan Anda sudah menjalankan Notebook dan menyimpan model ke folder artifacts/."
            )

        try:
            with open(path, 'rb') as f:
                model = pickle.load(f)
                self._loaded_models[model_type] = model
                print(f"System: Model {model_type.upper()} berhasil dimuat ke memori!")
                return model
        except Exception as e:
            raise RuntimeError(f"Gagal me-load file pickle. Error: {str(e)}")

    def get_model_metrics(self, model_type: str):
        """
        Mengambil statistik (AIC, BIC) dari model yang sedang aktif.
        """
        model = self.get_model(model_type)
        try:
            aic_val = model.aic
            bic_val = model.bic

            residuals = model.resid
            actuals = model.data.endog

            with np.errstate(divide='ignore', invalid='ignore'):
                mape_val = np.mean(np.abs(residuals/actuals)) * 100

            if np.isnan(mape_val):
                mape_val = 0.0

            if mape_val < 10:
                interpret = "⭐⭐⭐ Sangat Bagus (Akurat)"
            elif mape_val < 20:
                interpret = "⭐⭐ Bagus (Layak)"
            elif mape_val < 50:
                interpret = "⭐ Cukup (Perlu Hati-hati)"
            else:
                interpret = "❌ Buruk (Tidak Akurat)"


            return {
                "model_type": model_type,
                "aic": aic_val,
                "bic": bic_val,
                "hqic": model.hqic,
                "n_observations": int(model.nobs),

                "mape": round(mape_val, 2),
                "interpretation": interpret,

                "status": "Active"
            }
        except AttributeError:
            return {
                "model_type": model_type,
                "aic": 0.0, "bic": 0.0, "hqic": 0.0, "n_observations": 0,
                "mape": 0.0,
                "interpretation": f"Error calculating metrics: {str(e)}",
                "status": "Error"
            }

# ------------------------------------------------------------------------
# 3. INSTANCE GLOBAL
# Variabel 'loader' inilah yang akan di-import oleh file lain (predictor.py)
# ------------------------------------------------------------------------
loader = ModelLoader()

if __name__ == "__main__":
    print("Testing ModelLoader...")
    try:
        model = loader.get_model("sarima")
        print("Test Sukses: Object model ditemukan:", type(model))
    except Exception as e:
        print("Test Gagal:", e)