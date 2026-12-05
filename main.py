
import sys
from pathlib import Path

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
    QHeaderView,
    QAbstractItemView
)

from PyQt5.QtCore import Qt
from PyQt5.QtSql import (
    QSqlDatabase,
    QSqlQuery,
    QSqlTableModel
)

from ogrenci import Ui_MainWindow


class OgrenciUygulamasi(QMainWindow):

    def __init__(self):
        super().__init__()

        # Designer ekranını yükle
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Veritabanı bağlantısı
        self.veritabani_baglan()

        # Tablo modelini oluştur
        self.model_olustur()

        # Butonları bağla
        self.butonlari_bagla()

        # Öğrencileri listele
        self.listele()

    # ==========================================
    # 1. VERİTABANI BAĞLANTISI
    # ==========================================

    def veritabani_baglan(self):

        db_yolu = Path(__file__).resolve().parent / "ogrencidb.db"

        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName(str(db_yolu))

        if not self.db.open():
            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                self.db.lastError().text()
            )
            sys.exit(1)

        # Tablo oluştur
        sorgu = QSqlQuery(self.db)

        sql = """
            CREATE TABLE IF NOT EXISTS ogrenciler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ogrenci_no TEXT NOT NULL UNIQUE,
                ogrenci_adi TEXT NOT NULL,
                ogrenci_soyadi TEXT NOT NULL
            )
        """

        if not sorgu.exec_(sql):
            QMessageBox.critical(
                self,
                "Tablo Hatası",
                sorgu.lastError().text()
            )

    # ==========================================
    # 2. TABLO MODELİ
    # ==========================================

    def model_olustur(self):

        self.model = QSqlTableModel(self, self.db)

        self.model.setTable("ogrenciler")

        # Manuel kayıt işlemi
        self.model.setEditStrategy(
            QSqlTableModel.OnManualSubmit
        )

        self.model.select()

        # Sütun başlıkları
        self.model.setHeaderData(
            1, Qt.Horizontal, "Öğrenci No"
        )

        self.model.setHeaderData(
            2, Qt.Horizontal, "Öğrenci Adı"
        )

        self.model.setHeaderData(
            3, Qt.Horizontal, "Öğrenci Soyadı"
        )

        # TableView bağlantısı
        self.ui.tblView.setModel(self.model)

        # ID sütununu gizle
        self.ui.tblView.hideColumn(0)

        # Sütun genişlikleri
        self.ui.tblView.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        # Satır seçme ayarları
        self.ui.tblView.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.ui.tblView.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        # Tabloya tıklanınca bilgileri forma getir
        self.ui.tblView.clicked.connect(
            self.satir_sec
        )

    # ==========================================
    # 3. BUTON BAĞLANTILARI
    # ==========================================

    def butonlari_bagla(self):

        self.ui.btnEkle.clicked.connect(
            self.ogrenci_ekle
        )

        self.ui.btnSilme.clicked.connect(
            self.ogrenci_sil
        )

        self.ui.btnDuzelt.clicked.connect(
            self.ogrenci_guncelle
        )

        self.ui.btnArama.clicked.connect(
            self.ogrenci_ara
        )

    # ==========================================
    # 4. ÖĞRENCİ EKLEME
    # ==========================================

    def ogrenci_ekle(self):

        no = self.ui.lnEditNo.text().strip()
        ad = self.ui.lnEditAd.text().strip()
        soyad = self.ui.lnEditSoyad.text().strip()

        if not no or not ad or not soyad:

            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen bütün alanları doldurunuz!"
            )
            return

        # Yeni kayıt oluştur
        satir = self.model.rowCount()

        if not self.model.insertRow(satir):
            QMessageBox.critical(
                self,
                "Hata",
                self.model.lastError().text()
            )
            return

        # Alan değerlerini modele aktar
        self.model.setData(
            self.model.index(satir, 1), no
        )

        self.model.setData(
            self.model.index(satir, 2), ad
        )

        self.model.setData(
            self.model.index(satir, 3), soyad
        )

        # Veritabanına kaydet
        if self.model.submitAll():

            QMessageBox.information(
                self,
                "Başarılı",
                "Öğrenci başarıyla eklendi."
            )

            self.model.select()
            self.form_temizle()

        else:

            hata = self.model.lastError().text()

            self.model.revertAll()

            QMessageBox.critical(
                self,
                "Kayıt Hatası",
                hata
            )

    # ==========================================
    # 5. ÖĞRENCİ SİLME
    # ==========================================

    def ogrenci_sil(self):

        secili = self.ui.tblView.currentIndex()

        if not secili.isValid():

            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen tablodan öğrenci seçiniz!"
            )
            return

        satir = secili.row()

        cevap = QMessageBox.question(
            self,
            "Silme Onayı",
            "Seçili öğrenciyi silmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if cevap == QMessageBox.Yes:

            if self.model.removeRow(satir):

                if self.model.submitAll():

                    QMessageBox.information(
                        self,
                        "Başarılı",
                        "Öğrenci silindi."
                    )

                    self.model.select()
                    self.form_temizle()

                else:

                    hata = self.model.lastError().text()
                    self.model.revertAll()

                    QMessageBox.critical(
                        self,
                        "Silme Hatası",
                        hata
                    )

    # ==========================================
    # 6. ÖĞRENCİ GÜNCELLEME
    # ==========================================

    def ogrenci_guncelle(self):

        secili = self.ui.tblView.currentIndex()

        if not secili.isValid():

            QMessageBox.warning(
                self,
                "Uyarı",
                "Güncellenecek öğrenciyi tablodan seçiniz!"
            )
            return

        no = self.ui.lnEditNo.text().strip()
        ad = self.ui.lnEditAd.text().strip()
        soyad = self.ui.lnEditSoyad.text().strip()

        if not no or not ad or not soyad:

            QMessageBox.warning(
                self,
                "Uyarı",
                "Bütün alanları doldurunuz!"
            )
            return

        satir = secili.row()

        # Seçili öğrencinin bilgilerini güncelle
        self.model.setData(
            self.model.index(satir, 1), no
        )

        self.model.setData(
            self.model.index(satir, 2), ad
        )

        self.model.setData(
            self.model.index(satir, 3), soyad
        )

        if self.model.submitAll():

            QMessageBox.information(
                self,
                "Başarılı",
                "Öğrenci bilgileri güncellendi."
            )

            self.model.select()
            self.form_temizle()

        else:

            hata = self.model.lastError().text()

            self.model.revertAll()

            QMessageBox.critical(
                self,
                "Güncelleme Hatası",
                hata
            )

    # ==========================================
    # 7. ÖĞRENCİ ARAMA
    # ==========================================

    def ogrenci_ara(self):

        no = self.ui.lnEditNo.text().strip()
        ad = self.ui.lnEditAd.text().strip()
        soyad = self.ui.lnEditSoyad.text().strip()

        kosullar = []

        if no:
            deger = no.replace("'", "''")
            kosullar.append(
                f"ogrenci_no LIKE '%{deger}%'"
            )

        if ad:
            deger = ad.replace("'", "''")
            kosullar.append(
                f"ogrenci_adi LIKE '%{deger}%'"
            )

        if soyad:
            deger = soyad.replace("'", "''")
            kosullar.append(
                f"ogrenci_soyadi LIKE '%{deger}%'"
            )

        if not kosullar:

            self.model.setFilter("")
            self.model.select()

            return

        # Girilen alanlardan herhangi birine göre ara
        filtre = " OR ".join(kosullar)

        self.model.setFilter(filtre)

        if not self.model.select():

            QMessageBox.warning(
                self,
                "Arama Hatası",
                self.model.lastError().text()
            )
            return

        if self.model.rowCount() == 0:

            QMessageBox.information(
                self,
                "Sonuç",
                "Aradığınız öğrenci bulunamadı."
            )

    # ==========================================
    # 8. TABLODAN ÖĞRENCİ SEÇME
    # ==========================================

    def satir_sec(self, index):

        satir = index.row()

        no = self.model.data(
            self.model.index(satir, 1)
        )

        ad = self.model.data(
            self.model.index(satir, 2)
        )

        soyad = self.model.data(
            self.model.index(satir, 3)
        )

        self.ui.lnEditNo.setText(str(no))
        self.ui.lnEditAd.setText(str(ad))
        self.ui.lnEditSoyad.setText(str(soyad))

    # ==========================================
    # 9. FORM TEMİZLEME
    # ==========================================

    def form_temizle(self):

        self.ui.lnEditNo.clear()
        self.ui.lnEditAd.clear()
        self.ui.lnEditSoyad.clear()

        self.ui.tblView.clearSelection()

        self.ui.lnEditAd.setFocus()

    # ==========================================
    # 10. PROGRAM KAPANIRKEN
    # ==========================================

    def closeEvent(self, event):

        if self.db.isOpen():
            self.db.close()

        event.accept()


# ==============================================
# PROGRAMI BAŞLAT
# ==============================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    pencere = OgrenciUygulamasi()

    pencere.show()

    sys.exit(app.exec_())
