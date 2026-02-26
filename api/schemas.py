from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from typing import Optional, List, Literal

# =================================================================
# 1. SCHEMAS HARGA EMAS (GOLD PRICE)
# Digunakan untuk validasi data dari Database ke API (Response)
# =================================================================
class GoldPriceBase(BaseModel):
    """
    Schema dasar. Field ini wajib ada saat Input maupun Output.
    """
    date: date
    price: float = Field(..., gt=0, description="Harga emas (harus lebih besar dari 0)")

class GoldPriceCreate(GoldPriceBase):
    """
    Schema khusus saat user ingin INPUT data baru (POST).
    Mewarisi semua field dari GoldPriceBase.
    """
    pass 

class GoldPriceResponse(GoldPriceBase):
    """
    Schema khusus saat API memberikan OUTPUT (GET).
    Kita tambahkan 'id' karena database otomatis generate ID.
    """
    id: int

    model_config = ConfigDict(from_attributes=True)

# =================================================================
# 2. SCHEMAS PREDIKSI (FORECASTING)
# Digunakan nanti saat kita membuat endpoint prediksi AI
# =================================================================
class PredictionRequest(BaseModel):
    """
    Apa yang dikirim user saat minta prediksi?
    Contoh JSON Request:
    {
        "steps": 30,
        "model_type": "arima"
    }
    """
    steps: int = Field(
        30,
        ge=1,
        le=365,
        description="Jumlah hari ke depan yang ingin diprediksi (1 s/d 365 hari)"
    )
    model_type: Literal['arima', 'sarima'] = Field(
        default="sarima",
        description="Pilih jenis model AI: 'arima' atau 'sarima'",

    )

class PredictionItem(BaseModel):
    """
    Schema untuk setiap butir data harian.
    Sekarang menampung lower_bound & upper_bound.
    """
    date: date
    price: float
    lower_bound: float
    upper_bound: float

class PredictionResponse(BaseModel):
    """
    Format jawaban API setelah selesai memprediksi.
    """
    status: str
    model_used: str
    total_steps: int
    confidence_level: float
    data: List[PredictionItem]

    model_config = ConfigDict(from_attributes=True)

# =================================================================
# 3. SCHEMAS INFO MODEL (METRICS)
# =================================================================
class ModelMetricsResponse(BaseModel):
    """
    Schema untuk menampilkan kualitas statistik model.
    """
    model_type: str
    aic: float = Field(..., description="Akaike Information Criterion (Semakin kecil semakin bagus)")
    bic: float = Field(..., description="Bayesian Information Criterion (Semakin kecil semakin bagus)")

    mape: float = Field(...,description="Persentase Error Rata-rata (0-100%). Semakin kecil semakin bagus.")
    interpretation: str = Field(...,description="Penjelasan manusiawi (Sangat Bagus/Buruk)")

    hqic: float = Field(...,description="Hannan-Quinn Information Criterion")
    n_observations: int = Field(...,description="Jumlah data historis yang digunakan untuk melatih model")
    status: str = "Loaded"

