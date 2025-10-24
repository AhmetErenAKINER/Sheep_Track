import os
import sqlite3
from PyQt5 import QtWidgets

DB_PATH = os.path.abspath("Veritabani/SheepTrack.db")

def safe_get_text(ui, attr_name):
    return getattr(ui, attr_name).text().strip() if hasattr(ui, attr_name) else ""

def safe_get_current_text(ui, attr_name):
    return getattr(ui, attr_name).currentText() if hasattr(ui, attr_name) else ""

def safe_get_date_text(ui, attr_name):
    return getattr(ui, attr_name).text() if hasattr(ui, attr_name) else "1970-01-01"

def safe_get_value(ui, attr_name):
    return getattr(ui, attr_name).value() if hasattr(ui, attr_name) else 0

def combo_anne_doldur(ui):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT animal_id FROM animals 
            WHERE LOWER(TRIM(cinsiyet)) = 'd' 
            ORDER BY animal_id
        """)
        anneler = [row[0] for row in cursor.fetchall()]
        conn.close()

        ui.comboAnneID.clear()
        ui.comboAnneID.addItems(anneler)
    except Exception as e:
        ui.labelMessage.setText(f"⚠️ Anneler yüklenirken hata: {str(e)}")

def dogum_ekle(ui):
    anne_id = safe_get_current_text(ui, "comboAnneID")
    dogum_tarihi = safe_get_date_text(ui, "dateDogumTarihi")
    yavru_sayisi = safe_get_value(ui, "spinYavruSayisi")
    aciklama = safe_get_text(ui, "lineAciklama")

    if not anne_id or not dogum_tarihi or yavru_sayisi <= 0:
        ui.labelMessage.setText("⚠️ Lütfen zorunlu alanları doldurun ve yavru sayısını doğru girin.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO birth_records (anne_id, dogum_tarihi, yavru_sayisi, aciklama)
            VALUES (?, ?, ?, ?)
        """, (anne_id, dogum_tarihi, yavru_sayisi, aciklama))
        conn.commit()
        ui.labelMessage.setText("✅ Kayıt başarıyla eklendi.")
    except Exception as e:
        ui.labelMessage.setText(f"❌ Hata: {str(e)}")
    finally:
        conn.close()
        dogum_listele(ui)

def dogum_listele(ui):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM birth_records")
    rows = cursor.fetchall()
    conn.close()

    ui.tableDogum.setRowCount(0)
    for row_idx, row_data in enumerate(rows):
        ui.tableDogum.insertRow(row_idx)
        for col_idx, col_data in enumerate(row_data):
            ui.tableDogum.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

def dogum_sil(ui):
    selected_row = ui.tableDogum.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen silinecek satırı seçin.")
        return
    record_id = ui.tableDogum.item(selected_row, 0).text()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM birth_records WHERE record_id = ?", (record_id,))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("🗑️ Kayıt silindi.")
    dogum_listele(ui)

def dogum_guncelle(ui):
    selected_row = ui.tableDogum.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen güncellenecek satırı seçin.")
        return

    record_id = ui.tableDogum.item(selected_row, 0).text()
    anne_id = safe_get_current_text(ui, "comboAnneID")
    dogum_tarihi = safe_get_date_text(ui, "dateDogumTarihi")
    yavru_sayisi = safe_get_value(ui, "spinYavruSayisi")
    aciklama = safe_get_text(ui, "lineAciklama")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE birth_records SET anne_id = ?, dogum_tarihi = ?, yavru_sayisi = ?, aciklama = ?
        WHERE record_id = ?
    """, (anne_id, dogum_tarihi, yavru_sayisi, aciklama, record_id))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("✅ Kayıt güncellendi.")
    dogum_listele(ui)
