import sys
from pathlib import Path
from typing import Optional, List
from datetime import date as date_type

# ------------------------------------------------------------------------
# 1. SETUP PATH SYSTEM
# ------------------------------------------------------------------------
current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
sys.path.append(str(project_root))

from sqlalchemy.orm import Session
from sqlalchemy import desc
from src.models import GoldPrice, PredictionLog

# ========================================================================
# BAGIAN 1: OPERASI TABEL GOLD_PRICES (DATA HISTORIS)
# ========================================================================
def get_recent_price(db: Session, limit: int = 30) -> List[GoldPrice]:
    """
    Mengambil data harga emas terakhir dari database.
    Berguna untuk ditampilkan di grafik Dashboard sebagai 'Data Historis'.
    
    Args:
        db: Sesi database.
        limit: Jumlah hari terakhir yang mau diambil (default 30).
    
    Returns:
        List object GoldPrice, urut dari tanggal LAMA ke BARU (Chronological).
    """
    items = db.query(GoldPrice).order_by(desc(GoldPrice.date)).limit(limit).all()
    return items[::-1]

def get_prices(db: Session, skip: int = 0, limit: int = 100, sort_order: str = 'asc') -> List[GoldPrice]:
    """
    Mengambil data dengan pilihan urutan (asc/desc).
    """
    if sort_order == "dsc":
        return db.query(GoldPrice).order_by(desc(GoldPrice.date)).offset(skip).limit(limit).all()
    else:
        return db.query(GoldPrice).order_by(GoldPrice.date).offset(skip).limit(limit).all()

def create_price_entry(db: Session, date_val: date_type, price: float) -> GoldPrice:
    """
    Menyimpan satu data harga emas baru.
    Fungsi ini otomatis mengecek apakah tanggal tersebut sudah ada datanya.
    Jika sudah ada, dia TIDAK akan duplikat (Skip).
    """
    existing_price = db.query(GoldPrice).filter(GoldPrice.date == date_val).first()

    if existing_price:
        return existing_price
    
    new_entry = GoldPrice(date=date_val, price=price)
    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)
    return new_entry

def get_price_by_date(db: Session, date_val: date_type) -> Optional[GoldPrice]:
    """
    Mencari harga emas pada tanggal spesifik.
    """
    return db.query(GoldPrice).filter(GoldPrice.date == date_val).first()

# ========================================================================
# BAGIAN 2: OPERASI TABEL PREDICTION_LOGS (AUDIT / RIWAYAT)
# ========================================================================

def create_prediction_log(
        db: Session,
        model_used: str,
        steps: int,
        start_date: date_type,
        end_date: date_type,
        execution_time: float = 0.0
) -> PredictionLog:
    """
    Mencatat log bahwa ada user yang melakukan prediksi.
    Dipanggil otomatis oleh API setiap kali endpoint /predict diakses.
    """
    log_entry = PredictionLog(
        model_used=model_used,
        steps=steps,
        start_date=start_date,
        end_date=end_date,
        execution_time_ms=execution_time
    )

    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry

def get_prediction_log(db: Session, limit: int = 10) -> List[PredictionLog]:
    """
    Mengambil daftar riwayat prediksi terakhir.
    Berguna untuk halaman Admin atau Monitoring.
    """
    return db.query(PredictionLog).order_by(desc(PredictionLog.request_timestamp)).limit(limit).all()

# ========================================================================
# TEST AREA (Jalankan file ini langsung untuk cek fungsi)
# ========================================================================
if __name__  == "__main__":
    from src.database import SessionLocal, engine
    from src.models import Base
    from datetime import date

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    print("--- TESTING CRUD OPERATIONS ---")

    try:
        print("1. Menambah data dummy harga emas...")
        dummy_date = date(2023, 1, 1)
        item = create_price_entry(db, dummy_date, 1000000.0)
        print(f"    Sukses: ID={item.id}, Tgl={item.date}, Harga={item.price}")

        print("2. Mengambil data harga...")
        prices = get_recent_price(db, limit=5)
        print(f"   Ditemukan {len(prices)} data.")

        print("3. Mencatat log prediksi...")
        log = create_prediction_log(
            db,
            model_used="arima_test",
            steps=7,
            start_date=date(2023, 1, 2), 
            end_date=date(2023, 1, 9),
            execution_time=0.15
        )
        print(f"   Sukses Log ID={log.id} disimpan pada {log.request_timestamp}")
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

