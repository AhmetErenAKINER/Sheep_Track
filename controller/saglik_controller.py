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

def combo_hayvanlari_doldur(ui):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT animal_id FROM animals ORDER BY animal_id")
        hayvanlar = [row[0] for row in cursor.fetchall()]
        conn.close()

        ui.comboHayvanID.clear()
        ui.comboHayvanID.addItems(hayvanlar)
    except Exception as e:
        ui.labelMessage.setText(f"⚠️ Hayvanlar yüklenirken hata: {str(e)}")

def saglik_ekle(ui):
    animal_id = safe_get_current_text(ui, "comboHayvanID")
    islem_turu = "Sağlık"
    kategori = safe_get_current_text(ui, "comboKategori")
    tutar = safe_get_text(ui, "lineTutar")
    tarih = safe_get_date_text(ui, "dateEditTarih")
    aciklama = safe_get_text(ui, "lineAciklama")

    if not animal_id or not kategori or not tutar or not tarih:
        ui.labelMessage.setText("⚠️ Lütfen zorunlu alanları doldurun.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO health_records (animal_id, islem_turu, kategori, tutar, tarih, aciklama)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (animal_id, islem_turu, kategori, tutar, tarih, aciklama))
        conn.commit()
        ui.labelMessage.setText("✅ Kayıt başarıyla eklendi.")
    except Exception as e:
        ui.labelMessage.setText(f"❌ Hata: {str(e)}")
    finally:
        conn.close()
        saglik_listele(ui)

def saglik_listele(ui):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Sütun sırası: record_id, animal_id, kategori, tutar, tarih, aciklama
    cursor.execute("SELECT record_id, animal_id, kategori, tutar, tarih, aciklama FROM health_records")
    rows = cursor.fetchall()
    conn.close()

    ui.tableSaglik.setRowCount(0)
    for row_idx, row_data in enumerate(rows):
        ui.tableSaglik.insertRow(row_idx)
        for col_idx, col_data in enumerate(row_data):
            ui.tableSaglik.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

def saglik_sil(ui):
    selected_row = ui.tableSaglik.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen silinecek satırı seçin.")
        return
    record_id = ui.tableSaglik.item(selected_row, 0).text()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM health_records WHERE record_id = ?", (record_id,))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("🗑️ Kayıt silindi.")
    saglik_listele(ui)

def saglik_guncelle(ui):
    selected_row = ui.tableSaglik.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen güncellenecek satırı seçin.")
        return

    record_id = ui.tableSaglik.item(selected_row, 0).text()
    animal_id = safe_get_current_text(ui, "comboHayvanID")
    kategori = safe_get_current_text(ui, "comboKategori")
    tutar = safe_get_text(ui, "lineTutar")
    tarih = safe_get_date_text(ui, "dateEditTarih")
    aciklama = safe_get_text(ui, "lineAciklama")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE health_records SET animal_id = ?, kategori = ?, tutar = ?, tarih = ?, aciklama = ?
        WHERE record_id = ?
    """, (animal_id, kategori, tutar, tarih, aciklama, record_id))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("✅ Kayıt güncellendi.")
    saglik_listele(ui)
