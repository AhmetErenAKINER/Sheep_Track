import os
import sqlite3
from PyQt5 import QtWidgets
from PyQt5.QtCore import QDate

DB_PATH = os.path.abspath("Veritabani/SheepTrack.db")

def safe_get_text(ui, attr_name):
    return getattr(ui, attr_name).text().strip() if hasattr(ui, attr_name) else ""

def safe_get_current_text(ui, attr_name):
    return getattr(ui, attr_name).currentText() if hasattr(ui, attr_name) else ""

def safe_get_date_text(ui, attr_name):
    return getattr(ui, attr_name).text() if hasattr(ui, attr_name) else "1970-01-01"

def temizle_form(ui):
    if hasattr(ui, "lineAnimalID"):
        ui.lineAnimalID.clear()
    if hasattr(ui, "dateDogumTarihi"):
        ui.dateDogumTarihi.setDate(QDate.currentDate())
    if hasattr(ui, "comboCinsiyet"):
        ui.comboCinsiyet.setCurrentIndex(0)
    if hasattr(ui, "lineKilo"):
        ui.lineKilo.clear()
    if hasattr(ui, "lineIrk"):
        ui.lineIrk.clear()
    if hasattr(ui, "comboYasGrubu"):
        ui.comboYasGrubu.setCurrentIndex(0)

def hayvan_ekle(ui):
    animal_id = safe_get_text(ui, "lineAnimalID")
    dogum_tarihi = safe_get_date_text(ui, "dateDogumTarihi")
    cinsiyet = safe_get_current_text(ui, "comboCinsiyet")
    kilo = safe_get_text(ui, "lineKilo")
    irk = safe_get_text(ui, "lineIrk")
    yas_grubu = safe_get_current_text(ui, "comboYasGrubu")

    if animal_id == "" or animal_id == "Bilinmiyor":
        ui.labelMessage.setText("⚠️ Lütfen geçerli bir Hayvan ID girin.")
        return
    if dogum_tarihi == "":
        dogum_tarihi = "1970-01-01"
    if cinsiyet == "":
        cinsiyet = "D"
    if kilo == "":
        kilo = "0"
    if irk == "":
        irk = "Bilinmiyor"
    if yas_grubu == "":
        yas_grubu = "Yetişkin"

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO animals (animal_id, dogum_tarihi, cinsiyet, kilo, irk, yas_grubu)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (animal_id, dogum_tarihi, cinsiyet, kilo, irk, yas_grubu))
        conn.commit()
        ui.labelMessage.setText("✅ Hayvan başarıyla eklendi.")
        temizle_form(ui)
    except sqlite3.IntegrityError:
        ui.labelMessage.setText("❌ Bu hayvan ID zaten kayıtlı.")
    except Exception as e:
        ui.labelMessage.setText(f"❌ Hata: {str(e)}")
    finally:
        conn.close()
        hayvanlari_listele(ui)

def hayvanlari_listele(ui):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM animals")
    rows = cursor.fetchall()
    conn.close()

    ui.tableSuru.setRowCount(0)
    for row_idx, row_data in enumerate(rows):
        ui.tableSuru.insertRow(row_idx)
        for col_idx, col_data in enumerate(row_data):
            ui.tableSuru.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

def hayvan_sil(ui):
    selected_row = ui.tableSuru.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen silinecek satırı seçin.")
        return
    animal_id = ui.tableSuru.item(selected_row, 0).text()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM animals WHERE animal_id = ?", (animal_id,))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("🗑️ Kayıt silindi.")
    hayvanlari_listele(ui)

def hayvan_guncelle(ui):
    selected_row = ui.tableSuru.currentRow()
    if selected_row < 0:
        ui.labelMessage.setText("⚠️ Lütfen güncellenecek satırı seçin.")
        return

    animal_id = ui.tableSuru.item(selected_row, 0).text()
    dogum_tarihi = safe_get_date_text(ui, "dateDogumTarihi")
    cinsiyet = safe_get_current_text(ui, "comboCinsiyet")
    kilo = safe_get_text(ui, "lineKilo")
    irk = safe_get_text(ui, "lineIrk")
    yas_grubu = safe_get_current_text(ui, "comboYasGrubu")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE animals SET dogum_tarihi = ?, cinsiyet = ?, kilo = ?, irk = ?, yas_grubu = ?
        WHERE animal_id = ?
    """, (dogum_tarihi, cinsiyet, kilo, irk, yas_grubu, animal_id))
    conn.commit()
    conn.close()
    ui.labelMessage.setText("✅ Kayıt güncellendi.")
    hayvanlari_listele(ui)
