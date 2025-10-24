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

def finans_ekle(ui):
    kategori = safe_get_current_text(ui, "comboKategori")
    tutar = safe_get_text(ui, "lineTutar")
    tarih = safe_get_date_text(ui, "dateEditTarih")
    aciklama = safe_get_text(ui, "lineAciklama")

    if not kategori or not tutar or not tarih:
        ui.labelMessage.setText("⚠️ Lütfen zorunlu alanları doldurun.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO financial_logs (kategori, tutar, tarih, aciklama)
            VALUES (?, ?, ?, ?)
        """, (kategori, tutar, tarih, aciklama))
        conn.commit()
        ui.labelMessage.setText("✅ Kayıt başarıyla eklendi.")
    except Exception as e:
        ui.labelMessage.setText(f"❌ Hata: {str(e)}")
    finally:
        conn.close()
        finans_listele(ui)

def finans_listele(ui):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM financial_logs")
    rows = cursor.fetchall()
    conn.close()

    ui.tableFinansal.setRowCount(0)
    for row_idx, row_data in enumerate(rows):
        ui.tableFinansal.insertRow(row_idx)
        for col_idx, col_data in enumerate(row_data):
            ui.tableFinansal.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

def finans_sil(ui):
    selected_row = ui.tableFinansal.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen silinecek satırı seçin.")
        return
    log_id = ui.tableFinansal.item(selected_row, 0).text()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM financial_logs WHERE log_id = ?", (log_id,))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("🗑️ Kayıt silindi.")
    finans_listele(ui)

def finans_guncelle(ui):
    selected_row = ui.tableFinansal.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen güncellenecek satırı seçin.")
        return

    log_id = ui.tableFinansal.item(selected_row, 0).text()
    kategori = safe_get_current_text(ui, "comboKategori")
    tutar = safe_get_text(ui, "lineTutar")
    tarih = safe_get_date_text(ui, "dateEditTarih")
    aciklama = safe_get_text(ui, "lineAciklama")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE financial_logs SET kategori = ?, tutar = ?, tarih = ?, aciklama = ?
        WHERE log_id = ?
    """, (kategori, tutar, tarih, aciklama, log_id))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("✅ Kayıt güncellendi.")
    finans_listele(ui)
