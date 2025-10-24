import sys
import os
import sqlite3
from PyQt5 import QtCore
from PyQt5.QtWidgets import QApplication, QWidget

from TasarimPy.giris_ekrani_ui import Ui_GirisEkrani
from TasarimPy.secenekler_ui import Ui_AnaMenu
from TasarimPy.crud_ui import Ui_SuruListesi
from TasarimPy.saglik_kayitlari_ui import Ui_SaglikKayitlari
from TasarimPy.finans_kayitlari_ui import Ui_FinansalKayitlar
from TasarimPy.dogum_kayitlari_ui import Ui_DogumKayitlari

from controller.suru_controller import hayvan_ekle, hayvanlari_listele, hayvan_sil, hayvan_guncelle
from controller.saglik_controller import saglik_ekle, saglik_listele, saglik_sil, saglik_guncelle
from controller.finans_controller import finans_ekle, finans_listele, finans_sil, finans_guncelle
from controller.dogum_controller import dogum_ekle, dogum_listele, dogum_sil, dogum_guncelle

DB_PATH = os.path.abspath("Veritabani/SheepTrack.db")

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

def combo_anne_doldur(ui):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT animal_id FROM animals ORDER BY animal_id")
        anneler = [row[0] for row in cursor.fetchall()]
        conn.close()
        ui.comboAnneID.clear()
        ui.comboAnneID.addItems(anneler)
    except Exception as e:
        ui.labelMessage.setText(f"⚠️ Anneler yüklenirken hata: {str(e)}")

class GirisEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_GirisEkrani()
        self.ui.setupUi(self)
        self.setWindowTitle("Giriş Ekranı")
        self.ui.btnLogin.clicked.connect(self.giris_kontrol)
        self.ui.linePassword.returnPressed.connect(self.giris_kontrol)
        self.ui.lineUsername.returnPressed.connect(self.giris_kontrol)

    def giris_kontrol(self):
        kullanici = self.ui.lineUsername.text()
        sifre = self.ui.linePassword.text()
        if kullanici == "ilker" and sifre == "1234":
            self.menu = AnaMenu()
            self.menu.show()
            self.close()
        else:
            self.ui.labelError.setText("❌ Hatalı kullanıcı adı veya şifre!")

class AnaMenu(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_AnaMenu()
        self.ui.setupUi(self)
        self.setWindowTitle("Ana Menü")

        self.ui.btnSuruListele.clicked.connect(self.ac_suru)
        self.ui.btnSaglikKayitlari.clicked.connect(self.ac_saglik)
        self.ui.btnFinansalKayitlar.clicked.connect(self.ac_finans)
        self.ui.btnDogumKayitlari.clicked.connect(self.ac_dogum)
        self.ui.btnGeri_2.clicked.connect(self.geri_don)

    def keyPressEvent(self, event):
        if event.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter):
            focus_widget = self.focusWidget()
            if focus_widget == self.ui.btnSuruListele:
                self.ac_suru()
            elif focus_widget == self.ui.btnSaglikKayitlari:
                self.ac_saglik()
            elif focus_widget == self.ui.btnFinansalKayitlar:
                self.ac_finans()
            elif focus_widget == self.ui.btnDogumKayitlari:
                self.ac_dogum()
            elif focus_widget == self.ui.btnGeri_2:
                self.geri_don()
            event.accept()
        else:
            super().keyPressEvent(event)

    def ac_suru(self):
        self.hide()
        self.pencere = SuruEkrani()
        self.pencere.show()

    def ac_saglik(self):
        self.hide()
        self.pencere = SaglikEkrani()
        self.pencere.show()

    def ac_finans(self):
        self.hide()
        self.pencere = FinansEkrani()
        self.pencere.show()

    def ac_dogum(self):
        self.hide()
        self.pencere = DogumEkrani()
        self.pencere.show()

    def geri_don(self):
        self.close()
        self.geri = GirisEkrani()
        self.geri.show()

class SuruEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_SuruListesi()
        self.ui.setupUi(self)
        self.setWindowTitle("Sürü Listesi")

        self.ui.comboCinsiyet.addItems(["D", "E"])
        self.ui.comboYasGrubu.addItems(["Yavru", "Yetişkin"])

        self.ui.btnGeri_2.clicked.connect(self.geri_don)
        self.ui.btnYeniHayvan.clicked.connect(lambda: hayvan_ekle(self.ui))
        self.ui.btnSil.clicked.connect(lambda: hayvan_sil(self.ui))
        self.ui.btnGuncelle.clicked.connect(lambda: hayvan_guncelle(self.ui))

        self.ui.tableSuru.selectionModel().currentRowChanged.connect(
            lambda current, previous: self.tablo_secildi(current.row())
        )

        hayvanlari_listele(self.ui)

    def tablo_secildi(self, row):
        if row < 0:
            return
        ui = self.ui
        ui.lineAnimalID.setText(ui.tableSuru.item(row, 0).text())
        ui.dateDogumTarihi.setDate(QtCore.QDate.fromString(ui.tableSuru.item(row, 1).text(), "yyyy-MM-dd"))
        ui.comboCinsiyet.setCurrentText(ui.tableSuru.item(row, 2).text())
        ui.lineKilo.setText(ui.tableSuru.item(row, 3).text())
        ui.lineIrk.setText(ui.tableSuru.item(row, 4).text())
        ui.comboYasGrubu.setCurrentText(ui.tableSuru.item(row, 5).text())

    def geri_don(self):
        self.close()
        self.menu = AnaMenu()
        self.menu.show()

class SaglikEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_SaglikKayitlari()
        self.ui.setupUi(self)
        self.setWindowTitle("Sağlık Kayıtları")

        self.ui.comboKategori.addItems(["Aşı", "Kontrol", "Tedavi", "Diğer"])
        combo_hayvanlari_doldur(self.ui)

        self.ui.lineTutar.setPlaceholderText("Örn: 250")
        self.ui.lineAciklama.setPlaceholderText("Açıklama giriniz...")

        self.ui.btnGeri_2.clicked.connect(self.geri_don)
        self.ui.btnYeniKayit.clicked.connect(lambda: saglik_ekle(self.ui))
        self.ui.btnSil.clicked.connect(lambda: saglik_sil(self.ui))
        self.ui.btnGuncelle.clicked.connect(lambda: saglik_guncelle(self.ui))

        self.ui.tableSaglik.selectionModel().currentRowChanged.connect(
            lambda current, previous: self.tablo_secildi(current.row())
        )

        saglik_listele(self.ui)

    def tablo_secildi(self, row):
        if row < 0:
            return
        ui = self.ui
        ui.comboHayvanID.setCurrentText(ui.tableSaglik.item(row, 1).text())
        ui.comboKategori.setCurrentText(ui.tableSaglik.item(row, 2).text())
        ui.lineTutar.setText(ui.tableSaglik.item(row, 3).text())
        tarih_str = ui.tableSaglik.item(row, 4).text()
        tarih = QtCore.QDate.fromString(tarih_str, "d.M.yyyy")
        if not tarih.isValid():
            tarih = QtCore.QDate.fromString(tarih_str, "yyyy-MM-dd")
        ui.dateEditTarih.setDate(tarih)
        ui.lineAciklama.setText(ui.tableSaglik.item(row, 5).text())

    def geri_don(self):
        self.close()
        self.menu = AnaMenu()
        self.menu.show()

class FinansEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_FinansalKayitlar()
        self.ui.setupUi(self)
        self.setWindowTitle("Finansal Kayıtlar")

        self.ui.comboKategori.addItems(["Gelir", "Gider"])

        self.ui.lineTutar.setPlaceholderText("Örn: 1000")
        self.ui.lineAciklama.setPlaceholderText("Açıklama giriniz...")

        self.ui.btnGeri_2.clicked.connect(self.geri_don)
        self.ui.btnYeniKayit.clicked.connect(lambda: finans_ekle(self.ui))
        self.ui.btnSil.clicked.connect(lambda: finans_sil(self.ui))
        self.ui.btnGuncelle.clicked.connect(lambda: finans_guncelle(self.ui))

        finans_listele(self.ui)

    def geri_don(self):
        self.close()
        self.menu = AnaMenu()
        self.menu.show()

class DogumEkrani(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_DogumKayitlari()
        self.ui.setupUi(self)
        self.setWindowTitle("Doğum Kayıtları (1 Yaş Altı)")

        combo_anne_doldur(self.ui)

        self.ui.spinYavruSayisi.setMinimum(1)
        self.ui.lineAciklama.setPlaceholderText("Açıklama giriniz...")

        self.ui.btnGeri_2.clicked.connect(self.geri_don)
        self.ui.btnYeniKayit.clicked.connect(lambda: dogum_ekle(self.ui))
        self.ui.btnSil.clicked.connect(lambda: dogum_sil(self.ui))
        self.ui.btnGuncelle.clicked.connect(lambda: dogum_guncelle(self.ui))

        dogum_listele(self.ui)

    def geri_don(self):
        self.close()
        self.menu = AnaMenu()
        self.menu.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = GirisEkrani()
    pencere.show()
    sys.exit(app.exec_())
