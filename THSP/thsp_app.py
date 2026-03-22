"""
Tekdüzen Hesap Planı Not Uygulaması
Kaynak: Maliye Bakanlığı 1 Sıra No'lu MSUGT (26.12.1992 / 21447 sayılı R.G.)
Bağımlılık: Sıfır — sadece Python stdlib (tkinter dahili gelir)
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from tkinter import ttk, messagebox
import tkinter as tk
from typing import Optional

# ─── Sabitler ─────────────────────────────────────────────────────────────────

APP_TITLE = "Tekdüzen Hesap Planı – Not Uygulaması"
WIN_SIZE  = "1200x720"
DATA_DIR  = Path.home() / ".thsp_app"
DB_PATH   = DATA_DIR / "thsp.db"

RENK = {
    "bg":       "#1e1e2e",
    "sidebar":  "#181825",
    "card":     "#27273a",
    "accent":   "#89b4fa",
    "green":    "#a6e3a1",
    "red":      "#f38ba8",
    "text":     "#cdd6f4",
    "subtext":  "#6c7086",
    "border":   "#313244",
    "hover":    "#313244",
    "entry_bg": "#313244",
    "btn_save": "#89b4fa",
    "btn_del":  "#f38ba8",
    "btn_misc": "#45475a",
}

SINIF_RENK: dict[str, str] = {
    "1": "#89b4fa",
    "2": "#89dceb",
    "3": "#fab387",
    "4": "#f38ba8",
    "5": "#a6e3a1",
    "6": "#cba6f7",
    "7": "#fab387",
    "9": "#6c7086",
}

SINIF_ADI: dict[str, str] = {
    "1": "Dönen Varlıklar",
    "2": "Duran Varlıklar",
    "3": "Kısa Vadeli Yabancı Kaynaklar",
    "4": "Uzun Vadeli Yabancı Kaynaklar",
    "5": "Özkaynaklar",
    "6": "Gelir Tablosu Hesapları",
    "7": "Maliyet Hesapları",
    "9": "Nazım Hesaplar",
}

RESMI_THSP: dict[str, str] = {
    "100": "KASA",
    "101": "ALINAN ÇEKLER",
    "102": "BANKALAR",
    "103": "VERİLEN ÇEKLER VE ÖDEME EMİRLERİ (-)",
    "108": "DİĞER HAZIR DEĞERLER",
    "110": "HİSSE SENETLERİ",
    "111": "ÖZEL KESİM TAHVİL, SENET VE BONOLARI",
    "112": "KAMU KESİMİ TAHVİL, SENET VE BONOLARI",
    "118": "DİĞER MENKUL KIYMETLER",
    "119": "MENKUL KIYMETLER DEĞER DÜŞÜKLÜĞÜ KARŞILIĞI (-)",
    "120": "ALICILAR",
    "121": "ALACAK SENETLERİ",
    "122": "ALACAK SENETLERİ REESKONTU (-)",
    "126": "VERİLEN DEPOZİTO VE TEMİNATLAR",
    "128": "ŞÜPHELİ TİCARİ ALACAKLAR",
    "129": "ŞÜPHELİ TİCARİ ALACAKLAR KARŞILIĞI (-)",
    "131": "ORTAKLARDAN ALACAKLAR",
    "132": "İŞTİRAKLERDEN ALACAKLAR",
    "133": "BAĞLI ORTAKLIKLARDAN ALACAKLAR",
    "135": "PERSONELDEN ALACAKLAR",
    "136": "DİĞER ÇEŞİTLİ ALACAKLAR",
    "137": "DİĞER ALACAK SENETLERİ REESKONTU (-)",
    "138": "ŞÜPHELİ DİĞER ALACAKLAR",
    "139": "ŞÜPHELİ DİĞER ALACAKLAR KARŞILIĞI (-)",
    "150": "İLK MADDE VE MALZEME",
    "151": "YARI MAMULLER - ÜRETİM",
    "152": "MAMULLER",
    "153": "TİCARİ MALLAR",
    "157": "DİĞER STOKLAR",
    "158": "STOK DEĞER DÜŞÜKLÜĞÜ KARŞILIĞI (-)",
    "159": "VERİLEN SİPARİŞ AVANSLARI",
    "180": "GELECEK AYLARA AİT GİDERLER",
    "181": "GELİR TAHAKKUKLARI",
    "191": "İNDİRİLECEK KATMA DEĞER VERGİSİ",
    "192": "DİĞER KATMA DEĞER VERGİSİ",
    "193": "PEŞİN ÖDENEN VERGİLER VE FONLAR",
    "195": "İŞ AVANSLARI",
    "196": "PERSONEL AVANSLARI",
    "197": "SAYIM VE TESELLÜM EKSİKLİKLERİ (-)",
    "198": "DİĞER ÇEŞİTLİ DÖNEN VARLIKLAR",
    "199": "DİĞER DÖNEN VARLIKLAR KARŞILIĞI (-)",
    "220": "ALICILAR (Uzun Vadeli)",
    "221": "ALACAK SENETLERİ (Uzun Vadeli)",
    "222": "ALACAK SENETLERİ REESKONTU (-)",
    "226": "VERİLEN DEPOZİTO VE TEMİNATLAR (Uzun Vadeli)",
    "229": "ŞÜPHELİ TİCARİ ALACAKLAR KARŞILIĞI (-)",
    "230": "ORTAKLARDAN ALACAKLAR (Uzun Vadeli)",
    "231": "İŞTİRAKLERDEN ALACAKLAR (Uzun Vadeli)",
    "232": "BAĞLI ORTAKLIKLARDAN ALACAKLAR (Uzun Vadeli)",
    "235": "PERSONELDEN ALACAKLAR (Uzun Vadeli)",
    "236": "DİĞER ÇEŞİTLİ ALACAKLAR (Uzun Vadeli)",
    "237": "DİĞER ALACAK SENETLERİ REESKONTU (-)",
    "239": "ŞÜPHELİ DİĞER ALACAKLAR KARŞILIĞI (-)",
    "240": "BAĞLI MENKUL KIYMETLER",
    "241": "BAĞLI MENKUL KIYMETLER DEĞER DÜŞÜKLÜĞÜ KARŞILIĞI (-)",
    "242": "İŞTİRAKLER",
    "243": "İŞTİRAKLERE SERMAYE TAAHHÜTLERİ (-)",
    "244": "İŞTİRAKLER SERMAYE PAYLARI DEĞER DÜŞÜKLÜĞÜ KARŞILIĞI (-)",
    "245": "BAĞLI ORTAKLIKLAR",
    "246": "BAĞLI ORTAKLIKLARA SERMAYE TAAHHÜTLERİ (-)",
    "247": "BAĞLI ORTAKLIKLAR SERMAYE PAYLARI DEĞER DÜŞÜKLÜĞÜ KARŞILIĞI (-)",
    "248": "DİĞER MALİ DURAN VARLIKLAR",
    "249": "DİĞER MALİ DURAN VARLIKLAR KARŞILIĞI (-)",
    "250": "ARAZİ VE ARSALAR",
    "251": "YER ALTI VE YER ÜSTÜ DÜZENLERİ",
    "252": "BİNALAR",
    "253": "TESİS, MAKİNE VE CİHAZLAR",
    "254": "TAŞITLAR",
    "255": "DEMİRBAŞLAR",
    "256": "DİĞER MADDİ DURAN VARLIKLAR",
    "257": "BİRİKMİŞ AMORTİSMANLAR (-)",
    "258": "YAPILMAKTA OLAN YATIRIMLAR",
    "259": "VERİLEN AVANSLAR",
    "260": "HAKLAR",
    "261": "ŞEREFİYE",
    "262": "KURULUŞ VE ÖRGÜTLENME GİDERLERİ",
    "263": "ARAŞTIRMA VE GELİŞTİRME GİDERLERİ",
    "264": "ÖZEL MALİYETLER",
    "267": "DİĞER MADDİ OLMAYAN DURAN VARLIKLAR",
    "268": "BİRİKMİŞ İTFA PAYLARI (-)",
    "269": "VERİLEN AVANSLAR (Maddi Olmayan)",
    "270": "ARAMA GİDERLERİ",
    "271": "HAZIRLIK VE GELİŞTİRME GİDERLERİ",
    "277": "DİĞER ÖZEL TÜKENMEYE TABİ VARLIKLAR",
    "278": "BİRİKMİŞ TÜKENME PAYLARI (-)",
    "279": "VERİLEN AVANSLAR (Özel Tükenme)",
    "280": "GELECEK YILLARA AİT GİDERLER",
    "281": "GELİR TAHAKKUKLARI (Uzun Vadeli)",
    "291": "GELECEKTEKİ YATIRIMLAR İÇİN AVANSLAR",
    "299": "DİĞER DURAN VARLIKLAR KARŞILIĞI (-)",
    "300": "BANKA KREDİLERİ",
    "301": "FİNANSAL KİRALAMA İŞLEMLERİNDEN BORÇLAR",
    "302": "ERTELENMİŞ FİNANSAL KİRALAMA BORÇLANMA MALİYETLERİ (-)",
    "303": "UZUN VADELİ KREDİLERİN ANAPARA TAKSİTLERİ VE FAİZLERİ",
    "304": "TAHVİL ANAPARA BORÇ TAKSİT VE FAİZLERİ",
    "305": "ÇIKARILMIŞ BONOLAR VE SENETLER",
    "306": "ÇIKARILMIŞ DİĞER MENKUL KIYMETLER",
    "308": "MENKUL KIYMETLER İHRAÇ FARKI (-)",
    "309": "DİĞER MALİ BORÇLAR",
    "320": "SATICILAR",
    "321": "BORÇ SENETLERİ",
    "322": "BORÇ SENETLERİ REESKONTU (-)",
    "326": "ALINAN DEPOZİTO VE TEMİNATLAR",
    "329": "DİĞER TİCARİ BORÇLAR",
    "331": "ORTAKLARA BORÇLAR",
    "332": "İŞTİRAKLERE BORÇLAR",
    "333": "BAĞLI ORTAKLIKLARA BORÇLAR",
    "335": "PERSONELE BORÇLAR",
    "336": "DİĞER ÇEŞİTLİ BORÇLAR",
    "337": "DİĞER BORÇ SENETLERİ REESKONTU (-)",
    "340": "ALINAN SİPARİŞ AVANSLARI",
    "349": "ALINAN DİĞER AVANSLAR",
    "360": "ÖDENECEK VERGİ VE FONLAR",
    "361": "ÖDENECEK SOSYAL GÜVENLİK KESİNTİLERİ",
    "362": "ÖDENECEK DİĞER YÜKÜMLÜLÜKLER",
    "368": "VADESİ GEÇMİŞ, ERTELENMİŞ VEYA TAKSİTLENDİRİLMİŞ VERGİ VE DİĞER YÜKÜMLÜLÜKLER",
    "369": "DİĞER YÜKÜMLÜLÜKLER",
    "370": "DÖNEM KARI VERGİ VE DİĞER YASAL YÜKÜMLÜLÜK KARŞILIKLARI",
    "371": "DÖNEM KARININ PEŞİN ÖDENEN VERGİ VE DİĞER YÜKÜMLÜLÜKLERİ (-)",
    "372": "KIDEM TAZMİNATI KARŞILIĞI",
    "373": "MALİYET GİDERLERİ KARŞILIĞI",
    "379": "DİĞER BORÇ VE GİDER KARŞILIKLARI",
    "380": "GELECEK AYLARA AİT GELİRLER",
    "381": "GİDER TAHAKKUKLARI",
    "391": "HESAPLANAN KDV",
    "392": "DİĞER KATMA DEĞER VERGİSİ (Hesaplanan)",
    "397": "SAYIM VE TESELLÜM FAZLALIKLARI",
    "399": "DİĞER ÇEŞİTLİ KISA VADELİ YABANCI KAYNAKLAR",
    "400": "BANKA KREDİLERİ (Uzun Vadeli)",
    "401": "FİNANSAL KİRALAMA İŞLEMLERİNDEN BORÇLAR (Uzun Vadeli)",
    "402": "ERTELENMİŞ FİNANSAL KİRALAMA BORÇLANMA MALİYETLERİ (-)",
    "405": "ÇIKARILMIŞ TAHVİLLER",
    "407": "ÇIKARILMIŞ DİĞER MENKUL KIYMETLER",
    "408": "MENKUL KIYMETLER İHRAÇ FARKI (-)",
    "409": "DİĞER MALİ BORÇLAR (Uzun Vadeli)",
    "420": "SATICILAR (Uzun Vadeli)",
    "421": "BORÇ SENETLERİ (Uzun Vadeli)",
    "422": "BORÇ SENETLERİ REESKONTU (-)",
    "426": "ALINAN DEPOZİTO VE TEMİNATLAR (Uzun Vadeli)",
    "429": "DİĞER TİCARİ BORÇLAR (Uzun Vadeli)",
    "431": "ORTAKLARA BORÇLAR (Uzun Vadeli)",
    "432": "İŞTİRAKLERE BORÇLAR (Uzun Vadeli)",
    "433": "BAĞLI ORTAKLIKLARA BORÇLAR (Uzun Vadeli)",
    "436": "DİĞER ÇEŞİTLİ BORÇLAR (Uzun Vadeli)",
    "437": "DİĞER BORÇ SENETLERİ REESKONTU (-)",
    "440": "ALINAN SİPARİŞ AVANSLARI (Uzun Vadeli)",
    "449": "ALINAN DİĞER AVANSLAR (Uzun Vadeli)",
    "470": "KIDEM TAZMİNATI KARŞILIĞI (Uzun Vadeli)",
    "472": "DİĞER BORÇ VE GİDER KARŞILIKLARI (Uzun Vadeli)",
    "479": "DİĞER UZUN VADELİ YÜKÜMLÜLÜKLER KARŞILIKLARI",
    "480": "GELECEK YILLARA AİT GELİRLER",
    "481": "GİDER TAHAKKUKLARI (Uzun Vadeli)",
    "492": "GELECEKTEKİ YATIRIMLAR İÇİN YAPILAN AVANSLAR",
    "499": "DİĞER ÇEŞİTLİ UZUN VADELİ YABANCI KAYNAKLAR",
    "500": "SERMAYE",
    "501": "ÖDENMEMİŞ SERMAYE (-)",
    "502": "SERMAYE DÜZELTMESİ OLUMLU FARKLARI",
    "503": "SERMAYE DÜZELTMESİ OLUMSUZ FARKLARI (-)",
    "510": "HİSSE SENEDİ İHRAÇ PRİMLERİ",
    "511": "HİSSE SENEDİ İPTAL KARLARI",
    "512": "MADDİ DURAN VARLIK YENİDEN DEĞERLEME ARTIŞLARI",
    "513": "İŞTİRAKLER YENİDEN DEĞERLEME ARTIŞLARI",
    "514": "DİĞER SERMAYE YEDEKLERİ",
    "520": "YASAL YEDEKLER",
    "521": "STATÜ YEDEKLERİ",
    "522": "OLAĞANÜSTÜ YEDEKLER",
    "523": "DİĞER KAR YEDEKLERİ",
    "524": "MALİYET ARTIŞI FONLARI",
    "529": "DİĞER YEDEKLER",
    "570": "GEÇMİŞ YILLAR KARLARI",
    "580": "GEÇMİŞ YILLAR ZARARLARI (-)",
    "590": "DÖNEM NET KARI (ZARARI)",
    "591": "DÖNEM NET ZARARI (-)",
    "600": "YURTİÇİ SATIŞLAR",
    "601": "YURT DIŞI SATIŞLAR",
    "602": "DİĞER GELİRLER",
    "610": "SATIŞTAN İADELER (-)",
    "611": "SATIŞ İSKONTOLARI (-)",
    "612": "DİĞER İNDİRİMLER (-)",
    "620": "SATILAN MAMULLER MALİYETİ (-)",
    "621": "SATILAN TİCARİ MALLAR MALİYETİ (-)",
    "622": "SATILAN HİZMET MALİYETİ (-)",
    "623": "DİĞER SATIŞLARIN MALİYETİ (-)",
    "630": "ARAŞTIRMA VE GELİŞTİRME GİDERLERİ (-)",
    "631": "PAZARLAMA, SATIŞ VE DAĞITIM GİDERLERİ (-)",
    "632": "GENEL YÖNETİM GİDERLERİ (-)",
    "640": "İŞTİRAKLERDEN TEMETTÜ GELİRLERİ",
    "641": "BAĞLI ORTAKLIKLARDAN TEMETTÜ GELİRLERİ",
    "642": "FAİZ GELİRLERİ",
    "643": "KOMİSYON GELİRLERİ",
    "644": "KONUSU KALMAYAN KARŞILIKLAR",
    "645": "MENKUL KIYMET SATIŞ KARLARI",
    "646": "KAMBİYO KARLARI",
    "647": "REESKONT FAİZ GELİRLERİ",
    "648": "ENFLASYON DÜZELTMESİ KARLARI",
    "649": "DİĞER OLAĞAN GELİR VE KARLAR",
    "653": "KOMİSYON GİDERLERİ (-)",
    "654": "KARŞILIK GİDERLERİ (-)",
    "655": "MENKUL KIYMET SATIŞ ZARARLARI (-)",
    "656": "KAMBİYO ZARARLARI (-)",
    "657": "REESKONT FAİZ GİDERLERİ (-)",
    "658": "ENFLASYON DÜZELTMESİ ZARARLARI (-)",
    "659": "DİĞER OLAĞAN GİDER VE ZARARLAR (-)",
    "660": "KISA VADELİ BORÇLANMA GİDERLERİ (-)",
    "661": "UZUN VADELİ BORÇLANMA GİDERLERİ (-)",
    "671": "ÖNCEKİ DÖNEM GELİR VE KARLARI",
    "679": "DİĞER OLAĞANDIŞI GELİR VE KARLAR",
    "680": "ÇALIŞMAYAN KISIM GİDER VE ZARARLARI (-)",
    "681": "ÖNCEKİ DÖNEM GİDER VE ZARARLARI (-)",
    "689": "DİĞER OLAĞANDIŞI GİDER VE ZARARLAR (-)",
    "690": "DÖNEM KARI VEYA ZARARI",
    "691": "DÖNEM KARI VERGİ VE DİĞER YASAL YÜKÜMLÜLÜK KARŞILIKLARI (-)",
    "692": "DÖNEM NET KARI VEYA ZARARI",
    "698": "ENFLASYON DÜZELTMESİ HESABI",
    "700": "MALİYET MUHASEBESİ BAĞLANTI HESABI",
    "701": "MALİYET MUHASEBESİ YANSITMA HESABI",
    "710": "DİREKT İLK MADDE VE MALZEME GİDERLERİ",
    "711": "DİREKT İLK MADDE VE MALZEME GİDERLERİ YANSITMA HESABI",
    "712": "DİREKT İLK MADDE VE MALZEME FİYAT FARKI",
    "713": "DİREKT İLK MADDE VE MALZEME MİKTAR FARKI",
    "720": "DİREKT İŞÇİLİK GİDERLERİ",
    "721": "DİREKT İŞÇİLİK GİDERLERİ YANSITMA HESABI",
    "722": "DİREKT İŞÇİLİK ÜCRET FARKI",
    "723": "DİREKT İŞÇİLİK VERİM FARKI",
    "730": "GENEL ÜRETİM GİDERLERİ",
    "731": "GENEL ÜRETİM GİDERLERİ YANSITMA HESABI",
    "732": "GENEL ÜRETİM GİDERLERİ BÜTÇE FARKI",
    "733": "GENEL ÜRETİM GİDERLERİ VERİMLİLİK FARKI",
    "734": "GENEL ÜRETİM GİDERLERİ HACİM FARKI",
    "740": "HİZMET ÜRETİM MALİYETİ",
    "741": "HİZMET ÜRETİM MALİYETİ YANSITMA HESABI",
    "750": "ARAŞTIRMA VE GELİŞTİRME GİDERLERİ",
    "751": "ARAŞTIRMA VE GELİŞTİRME GİDERLERİ YANSITMA HESABI",
    "760": "PAZARLAMA SATIŞ VE DAĞITIM GİDERLERİ",
    "761": "PAZARLAMA SATIŞ VE DAĞITIM GİDERLERİ YANSITMA HESABI",
    "770": "GENEL YÖNETİM GİDERLERİ",
    "771": "GENEL YÖNETİM GİDERLERİ YANSITMA HESABI",
    "780": "FİNANSMAN GİDERLERİ",
    "781": "FİNANSMAN GİDERLERİ YANSITMA HESABI",
    "790": "İLK MADDE VE MALZEME GİDERLERİ (7/B)",
    "791": "İŞÇİ ÜCRET VE GİDERLERİ (7/B)",
    "792": "MEMUR ÜCRET VE GİDERLERİ (7/B)",
    "793": "DIŞARIDAN SAĞLANAN FAYDA VE HİZMETLER (7/B)",
    "794": "ÇEŞİTLİ GİDERLER (7/B)",
    "795": "VERGİ, RESİM VE HARÇLAR (7/B)",
    "796": "AMORTİSMANLAR VE TÜKENME PAYLARI (7/B)",
    "797": "FİNANSMAN GİDERLERİ (7/B)",
    "798": "GİDER ÇEŞİTLERİ YANSITMA HESAPLARI",
    "799": "ÜRETİM MALİYET HESABI",
    "900": "NAZIM HESAPLAR AKTİF",
    "901": "TAAHHÜT GİDERLERİ",
    "902": "REHİNLİ KIYMETLER",
    "903": "TEMİNAT MEKTUPLARI",
    "904": "ALINAN AVANSLAR (Nazım)",
    "905": "VERİLEN AVANSLAR (Nazım)",
    "950": "NAZIM HESAPLAR PASİF",
    "951": "TAAHHÜT KARŞILIKLARI",
    "952": "REHİN KARŞILIKLARI",
    "953": "TEMİNAT MEKTUPLARI KARŞILIKLARI",
    "980": "TÜREV FİNANSAL ARAÇLAR",
    "990": "DİĞER NAZIM HESAPLAR",
    "999": "DİĞER NAZIM HESAPLAR KARŞILIKLARI",
}


# ─── Repository ───────────────────────────────────────────────────────────────

class Repository:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._db_path = DB_PATH
        self._json_path = DATA_DIR / "notlar.json"
        self._tablolari_olustur()
        self._json_migrate_et()

    def _tablolari_olustur(self) -> None:
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS notlar (
                    kod TEXT PRIMARY KEY,
                    metin TEXT,
                    guncelleme TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ozel_hesaplar (
                    kod TEXT PRIMARY KEY,
                    ad TEXT,
                    aciklama TEXT,
                    olusturma TEXT,
                    guncelleme TEXT
                )
                """
            )

    def _json_migrate_et(self) -> None:
        try:
            ham = self._json_path.read_text(encoding="utf-8")
            veri = json.loads(ham)
        except (FileNotFoundError, json.JSONDecodeError):
            return

        if not isinstance(veri, dict):
            return

        now = datetime.now().isoformat(timespec="seconds")
        with sqlite3.connect(self._db_path) as conn:
            for kod, metin in veri.items():
                if not isinstance(kod, str) or not isinstance(metin, str):
                    continue
                conn.execute(
                    """
                    INSERT OR REPLACE INTO notlar (kod, metin, guncelleme)
                    VALUES (?, ?, ?)
                    """,
                    (kod, metin, now),
                )
        self._json_path.unlink(missing_ok=True)

    def hesap_adi(self, kod: str) -> Optional[str]:
        resmi = RESMI_THSP.get(kod)
        if resmi is not None:
            return resmi
        with sqlite3.connect(self._db_path) as conn:
            satir = conn.execute(
                "SELECT ad FROM ozel_hesaplar WHERE kod = ?",
                (kod,),
            ).fetchone()
        return satir[0] if satir else None

    def ara(self, sorgu: str) -> list[tuple[str, str]]:
        s = sorgu.upper().strip()
        resmi = [
            (k, v)
            for k, v in sorted(RESMI_THSP.items(), key=lambda x: int(x[0]))
            if s in k or s in v
        ]
        with sqlite3.connect(self._db_path) as conn:
            ozel = conn.execute(
                """
                SELECT kod, ad
                FROM ozel_hesaplar
                WHERE UPPER(kod) LIKE ? OR UPPER(ad) LIKE ? OR UPPER(aciklama) LIKE ?
                ORDER BY CAST(kod AS INTEGER), kod
                """,
                (f"%{s}%", f"%{s}%", f"%{s}%"),
            ).fetchall()
        return resmi + [(kod, ad) for kod, ad in ozel if kod not in RESMI_THSP]

    def not_getir(self, kod: str) -> Optional[str]:
        with sqlite3.connect(self._db_path) as conn:
            satir = conn.execute(
                "SELECT metin FROM notlar WHERE kod = ?",
                (kod,),
            ).fetchone()
        return satir[0] if satir else None

    def not_kaydet(self, kod: str, metin: str) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO notlar (kod, metin, guncelleme)
                VALUES (?, ?, ?)
                """,
                (kod, metin, now),
            )

    def not_sil(self, kod: str) -> bool:
        with sqlite3.connect(self._db_path) as conn:
            cur = conn.execute("DELETE FROM notlar WHERE kod = ?", (kod,))
        return cur.rowcount > 0

    def tum_notlar(self) -> list[tuple[str, str, str]]:
        with sqlite3.connect(self._db_path) as conn:
            satirlar = conn.execute(
                "SELECT kod, metin FROM notlar ORDER BY CAST(kod AS INTEGER), kod"
            ).fetchall()
        return [
            (kod, self.hesap_adi(kod) or "Bilinmiyor", metin)
            for kod, metin in satirlar
        ]

    def not_sayisi(self) -> int:
        with sqlite3.connect(self._db_path) as conn:
            satir = conn.execute("SELECT COUNT(*) FROM notlar").fetchone()
        return int(satir[0]) if satir else 0

    def ozel_hesap_ekle(self, kod: str, ad: str, aciklama: str = "") -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                INSERT INTO ozel_hesaplar (kod, ad, aciklama, olusturma, guncelleme)
                VALUES (?, ?, ?, ?, ?)
                """,
                (kod, ad, aciklama, now, now),
            )

    def ozel_hesap_guncelle(self, kod: str, ad: str, aciklama: str = "") -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                UPDATE ozel_hesaplar
                SET ad = ?, aciklama = ?, guncelleme = ?
                WHERE kod = ?
                """,
                (ad, aciklama, now, kod),
            )

    def ozel_hesap_sil(self, kod: str) -> bool:
        with sqlite3.connect(self._db_path) as conn:
            cur = conn.execute("DELETE FROM ozel_hesaplar WHERE kod = ?", (kod,))
            conn.execute("DELETE FROM notlar WHERE kod = ?", (kod,))
        return cur.rowcount > 0

    def tum_ozel_hesaplar(self) -> list[tuple[str, str, str]]:
        with sqlite3.connect(self._db_path) as conn:
            satirlar = conn.execute(
                """
                SELECT kod, ad, COALESCE(aciklama, '')
                FROM ozel_hesaplar
                ORDER BY CAST(kod AS INTEGER), kod
                """
            ).fetchall()
        return [(kod, ad, aciklama) for kod, ad, aciklama in satirlar]

    def ozel_mi(self, kod: str) -> bool:
        with sqlite3.connect(self._db_path) as conn:
            satir = conn.execute(
                "SELECT 1 FROM ozel_hesaplar WHERE kod = ?",
                (kod,),
            ).fetchone()
        return satir is not None


# ─── Tüm Notlar Penceresi ─────────────────────────────────────────────────────

class TumNotlarPencere(tk.Toplevel):
    def __init__(self, parent, notlar: list[tuple[str, str, str]]) -> None:
        super().__init__(parent)
        self.title("Tüm Notlar")
        self.geometry("860x500")
        self.configure(bg=RENK["bg"])
        self.grab_set()
        self._kur(notlar)

    def _kur(self, notlar: list[tuple[str, str, str]]) -> None:
        tk.Label(
            self, text=f"Kayıtlı Notlar  ({len(notlar)} adet)",
            bg=RENK["bg"], fg=RENK["text"],
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", padx=16, pady=(16, 8))

        frame = tk.Frame(self, bg=RENK["bg"])
        frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("N.Treeview",
            background=RENK["card"], foreground=RENK["text"],
            fieldbackground=RENK["card"], rowheight=28,
            font=("Segoe UI", 11))
        style.configure("N.Treeview.Heading",
            background=RENK["sidebar"], foreground=RENK["subtext"],
            font=("Segoe UI", 11, "bold"))
        style.map("N.Treeview",
            background=[("selected", RENK["accent"])],
            foreground=[("selected", "#1e1e2e")])

        cols = ("kod", "ad", "not")
        tree = ttk.Treeview(frame, columns=cols, show="headings",
                            height=16, style="N.Treeview")
        tree.heading("kod", text="Kod")
        tree.heading("ad",  text="Hesap Adı")
        tree.heading("not", text="Not")
        tree.column("kod", width=70,  anchor="center", stretch=False)
        tree.column("ad",  width=270, anchor="w")
        tree.column("not", width=460, anchor="w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        if not notlar:
            tree.insert("", "end", values=("—", "Henüz not yok", "—"))
        else:
            for kod, ad, metin in notlar:
                tree.insert("", "end", values=(kod, ad, metin))


class RehberPencere(tk.Toplevel):
    def __init__(self, parent: "App", repo: Repository) -> None:
        super().__init__(parent)
        self._parent = parent
        self._repo = repo
        self._hesaplar = sorted(RESMI_THSP.items(), key=lambda x: int(x[0]))
        self._notlu_kodlar = {kod for kod, _, _ in self._repo.tum_notlar()}

        self.title("Hesap Planı Rehberi")
        self.geometry("1000x600")
        self.configure(bg=RENK["bg"])
        self._kur()

    def _kur(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "R.Treeview",
            background=RENK["card"],
            foreground=RENK["text"],
            fieldbackground=RENK["card"],
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "R.Treeview.Heading",
            background=RENK["sidebar"],
            foreground=RENK["subtext"],
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "R.Treeview",
            background=[("selected", RENK["accent"])],
            foreground=[("selected", RENK["bg"])],
        )
        style.configure(
            "R.TNotebook",
            background=RENK["bg"],
            borderwidth=0,
        )
        style.configure(
            "R.TNotebook.Tab",
            background=RENK["sidebar"],
            foreground=RENK["subtext"],
            padding=(14, 8),
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "R.TNotebook.Tab",
            background=[("selected", RENK["card"])],
            foreground=[("selected", RENK["text"])],
        )

        notebook = ttk.Notebook(self, style="R.TNotebook")
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        tum_hesaplar = tk.Frame(notebook, bg=RENK["bg"])
        notlar = tk.Frame(notebook, bg=RENK["bg"])
        notebook.add(tum_hesaplar, text="Tüm Hesap Planı")
        notebook.add(notlar, text="Kayıtlı Notlar")

        self._kur_tum_hesaplar_sekmesi(tum_hesaplar)
        self._kur_notlar_sekmesi(notlar)

    def _kur_tum_hesaplar_sekmesi(self, parent: tk.Frame) -> None:
        self._rehber_arama_var = tk.StringVar()
        self._rehber_arama_var.trace_add("write", self._rehber_hesaplari_filtrele)

        arama = tk.Entry(
            parent,
            textvariable=self._rehber_arama_var,
            bg=RENK["entry_bg"],
            fg=RENK["text"],
            insertbackground=RENK["text"],
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
        )
        arama.pack(fill="x", padx=8, pady=(8, 6), ipady=6)

        frame = tk.Frame(parent, bg=RENK["bg"])
        frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        cols = ("kod", "sinif", "ad")
        self._hesap_tree = ttk.Treeview(frame, columns=cols, show="headings", style="R.Treeview")
        self._hesap_tree.heading("kod", text="Kod")
        self._hesap_tree.heading("sinif", text="Sınıf")
        self._hesap_tree.heading("ad", text="Hesap Adı")
        self._hesap_tree.column("kod", width=80, anchor="center", stretch=False)
        self._hesap_tree.column("sinif", width=180, anchor="w", stretch=False)
        self._hesap_tree.column("ad", width=500, anchor="w")

        for sinif, renk in SINIF_RENK.items():
            self._hesap_tree.tag_configure(f"sinif_{sinif}", background=renk, foreground=RENK["bg"])

        sb = ttk.Scrollbar(frame, orient="vertical", command=self._hesap_tree.yview)
        self._hesap_tree.configure(yscrollcommand=sb.set)
        self._hesap_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._hesaplari_doldur(self._hesaplar)

    def _hesaplari_doldur(self, hesaplar: list[tuple[str, str]]) -> None:
        for item in self._hesap_tree.get_children():
            self._hesap_tree.delete(item)

        for kod, ad in hesaplar:
            sinif_adi = SINIF_ADI.get(kod[0], "Bilinmiyor")
            ad_metin = f"● {ad}" if kod in self._notlu_kodlar else ad
            self._hesap_tree.insert(
                "",
                "end",
                values=(kod, sinif_adi, ad_metin),
                tags=(f"sinif_{kod[0]}",),
            )

    def _rehber_hesaplari_filtrele(self, *_) -> None:
        sorgu = self._rehber_arama_var.get().upper().strip()
        filtreli = [
            (kod, ad)
            for kod, ad in self._hesaplar
            if not sorgu or sorgu in kod or sorgu in ad
        ]
        self._hesaplari_doldur(filtreli)

    def _kur_notlar_sekmesi(self, parent: tk.Frame) -> None:
        frame = tk.Frame(parent, bg=RENK["bg"])
        frame.pack(fill="both", expand=True, padx=8, pady=8)

        cols = ("kod", "ad", "not")
        self._notlar_tree = ttk.Treeview(frame, columns=cols, show="headings", style="R.Treeview")
        self._notlar_tree.heading("kod", text="Kod")
        self._notlar_tree.heading("ad", text="Hesap Adı")
        self._notlar_tree.heading("not", text="Not")
        self._notlar_tree.column("kod", width=80, anchor="center", stretch=False)
        self._notlar_tree.column("ad", width=280, anchor="w", stretch=False)
        self._notlar_tree.column("not", width=500, anchor="w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=self._notlar_tree.yview)
        self._notlar_tree.configure(yscrollcommand=sb.set)
        self._notlar_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for kod, ad, metin in self._repo.tum_notlar():
            self._notlar_tree.insert("", "end", values=(kod, ad, metin))

        self._notlar_tree.bind("<Double-1>", self._not_satiri_sec)

    def _not_satiri_sec(self, *_) -> None:
        secili = self._notlar_tree.focus()
        if not secili:
            return
        kod = self._notlar_tree.item(secili, "values")[0]
        self._parent._hesabi_sec(kod)


class OzelHesapYonetimPencere(tk.Toplevel):
    def __init__(self, parent: "App", repo: Repository, on_close) -> None:
        super().__init__(parent)
        self._repo = repo
        self._on_close = on_close

        self.title("Özel Hesaplar")
        self.geometry("800x550")
        self.configure(bg=RENK["bg"])
        self.protocol("WM_DELETE_WINDOW", self._kapat)
        self._kur()
        self._liste_yenile()

    def _kur(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "OH.Treeview",
            background=RENK["card"],
            foreground=RENK["text"],
            fieldbackground=RENK["card"],
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "OH.Treeview.Heading",
            background=RENK["sidebar"],
            foreground=RENK["subtext"],
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "OH.Treeview",
            background=[("selected", RENK["accent"])],
            foreground=[("selected", RENK["bg"])],
        )

        ust = tk.Frame(self, bg=RENK["bg"])
        ust.pack(fill="both", expand=True, padx=12, pady=(12, 8))

        cols = ("kod", "ad", "aciklama")
        self._tree = ttk.Treeview(ust, columns=cols, show="headings", style="OH.Treeview")
        self._tree.heading("kod", text="Kod")
        self._tree.heading("ad", text="Hesap Adı")
        self._tree.heading("aciklama", text="Açıklama")
        self._tree.column("kod", width=80, anchor="center", stretch=False)
        self._tree.column("ad", width=300, anchor="w", stretch=False)
        self._tree.column("aciklama", width=320, anchor="w")
        self._tree.pack(side="left", fill="both", expand=True)
        self._tree.bind("<<TreeviewSelect>>", self._seciliyi_forma_yukle)

        sb = ttk.Scrollbar(ust, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")

        alt = tk.Frame(self, bg=RENK["card"])
        alt.pack(fill="x", padx=12, pady=(0, 12))
        alt.columnconfigure(1, weight=1)

        tk.Label(alt, text="Hesap Kodu", bg=RENK["card"], fg=RENK["text"], font=("Segoe UI", 10)).grid(
            row=0, column=0, padx=10, pady=(10, 6), sticky="w"
        )
        self._kod_var = tk.StringVar()
        self._kod_entry = tk.Entry(
            alt,
            textvariable=self._kod_var,
            bg=RENK["entry_bg"],
            fg=RENK["text"],
            insertbackground=RENK["text"],
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
            validate="key",
            validatecommand=(self.register(self._kod_validate), "%P"),
        )
        self._kod_entry.grid(row=0, column=1, padx=10, pady=(10, 6), sticky="ew", ipady=6)

        tk.Label(alt, text="Hesap Adı", bg=RENK["card"], fg=RENK["text"], font=("Segoe UI", 10)).grid(
            row=1, column=0, padx=10, pady=6, sticky="w"
        )
        self._ad_var = tk.StringVar()
        self._ad_entry = tk.Entry(
            alt,
            textvariable=self._ad_var,
            bg=RENK["entry_bg"],
            fg=RENK["text"],
            insertbackground=RENK["text"],
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
        )
        self._ad_entry.grid(row=1, column=1, padx=10, pady=6, sticky="ew", ipady=6)

        tk.Label(alt, text="Açıklama", bg=RENK["card"], fg=RENK["text"], font=("Segoe UI", 10)).grid(
            row=2, column=0, padx=10, pady=6, sticky="w"
        )
        self._aciklama_var = tk.StringVar()
        self._aciklama_entry = tk.Entry(
            alt,
            textvariable=self._aciklama_var,
            bg=RENK["entry_bg"],
            fg=RENK["text"],
            insertbackground=RENK["text"],
            relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
        )
        self._aciklama_entry.grid(row=2, column=1, padx=10, pady=6, sticky="ew", ipady=6)

        btn_frame = tk.Frame(alt, bg=RENK["card"])
        btn_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=(10, 12), sticky="w")

        self._btn(btn_frame, "Ekle", self._ekle, RENK["btn_save"], "#1e1e2e").pack(side="left", padx=(0, 6))
        self._btn(btn_frame, "Güncelle", self._guncelle, RENK["btn_misc"], RENK["text"]).pack(side="left", padx=(0, 6))
        self._btn(btn_frame, "Sil", self._sil, RENK["btn_del"], "#1e1e2e").pack(side="left")

    @staticmethod
    def _btn(parent, text: str, cmd, bg: str, fg: str) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            font=("Segoe UI", 10),
            cursor="hand2",
            padx=8,
            pady=5,
        )

    @staticmethod
    def _kod_validate(yeni: str) -> bool:
        return len(yeni) <= 10 and (yeni.isdigit() or yeni == "")

    def _liste_yenile(self) -> None:
        for item in self._tree.get_children():
            self._tree.delete(item)
        for kod, ad, aciklama in self._repo.tum_ozel_hesaplar():
            self._tree.insert("", "end", values=(kod, ad, aciklama))

    def _seciliyi_forma_yukle(self, *_) -> None:
        secili = self._tree.focus()
        if not secili:
            return
        kod, ad, aciklama = self._tree.item(secili, "values")
        self._kod_var.set(kod)
        self._ad_var.set(ad)
        self._aciklama_var.set(aciklama)

    def _silinecek_kaydi_al(self) -> tuple[str, str] | None:
        secili = self._tree.focus()
        if secili:
            kod, ad, _ = self._tree.item(secili, "values")
            return str(kod), str(ad)

        kod = self._kod_var.get().strip()
        if not kod:
            return None

        for kayit_kod, kayit_ad, _ in self._repo.tum_ozel_hesaplar():
            if kayit_kod == kod:
                return kayit_kod, kayit_ad
        return kod, ""

    def _form_bilgisi(self) -> tuple[str, str, str] | None:
        kod = self._kod_var.get().strip()
        ad = self._ad_var.get().strip()
        aciklama = self._aciklama_var.get().strip()

        if not kod:
            messagebox.showerror("Hata", "Kod boş olamaz")
            return None
        if not kod.isdigit():
            messagebox.showerror("Hata", "Kod sadece rakam olmalı")
            return None
        if not ad:
            messagebox.showerror("Hata", "Hesap adı boş olamaz")
            return None
        return kod, ad, aciklama

    def _ekle(self) -> None:
        veri = self._form_bilgisi()
        if not veri:
            return
        kod, ad, aciklama = veri

        if kod in RESMI_THSP:
            messagebox.showerror("Hata", "Bu kod resmi THSP'de zaten tanımlı.")
            return

        if self._repo.ozel_mi(kod):
            self._repo.ozel_hesap_guncelle(kod, ad, aciklama)
        else:
            self._repo.ozel_hesap_ekle(kod, ad, aciklama)
        self._liste_yenile()

    def _guncelle(self) -> None:
        veri = self._form_bilgisi()
        if not veri:
            return
        kod, ad, aciklama = veri
        if kod in RESMI_THSP:
            messagebox.showerror("Hata", "Bu kod resmi THSP'de zaten tanımlı.")
            return
        if not self._repo.ozel_mi(kod):
            messagebox.showwarning("Uyarı", "Güncellenecek özel hesap bulunamadı.")
            return
        self._repo.ozel_hesap_guncelle(kod, ad, aciklama)
        self._liste_yenile()

    def _sil(self) -> None:
        kayit = self._silinecek_kaydi_al()
        if not kayit:
            messagebox.showwarning("Uyarı", "Silmek için listeden bir satır seçin veya kod girin.")
            return
        kod, ad = kayit

        soru = f"{kod} kodlu özel hesap silinsin mi?"
        if ad:
            soru = f"{kod} - {ad} özel hesabı silinsin mi?"
        if not messagebox.askyesno("Onay", soru):
            return

        if not self._repo.ozel_hesap_sil(kod):
            messagebox.showwarning("Uyarı", "Silinecek özel hesap bulunamadı.")
            return
        self._kod_var.set("")
        self._ad_var.set("")
        self._aciklama_var.set("")
        self._liste_yenile()
        messagebox.showinfo("Başarılı", f"{kod} kodlu özel hesap silindi.")

    def _kapat(self) -> None:
        self._on_close()
        self.destroy()


# ─── Ana Uygulama ─────────────────────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        try:
            from logo import create_logo_image, create_favicon
        except ImportError:
            create_logo_image = create_favicon = lambda **kw: None

        self._repo = Repository()
        self._aktif_kod: Optional[str] = None
        self._logo_img = create_logo_image(root=self, size=40)
        self._favicon_img = create_favicon(root=self, size=32)

        self.title(APP_TITLE)
        self.geometry(WIN_SIZE)
        self.minsize(900, 580)
        self.configure(bg=RENK["bg"])
        if self._favicon_img is not None:
            self.iconphoto(True, self._favicon_img)
        self._kur_ui()

    def _kur_ui(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._kur_sidebar()
        self._kur_main()

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _kur_sidebar(self) -> None:
        sb = tk.Frame(self, bg=RENK["sidebar"], width=300)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.rowconfigure(3, weight=1)
        sb.columnconfigure(0, weight=1)

        baslik = tk.Frame(sb, bg=RENK["sidebar"])
        baslik.grid(row=0, column=0, padx=16, pady=(18, 0), sticky="w")
        if self._logo_img is not None:
            tk.Label(baslik, image=self._logo_img, bg=RENK["sidebar"]).pack(
                side="left", padx=(0, 10)
            )
        tk.Label(
            baslik,
            text="THSP",
            bg=RENK["sidebar"],
            fg=RENK["accent"],
            font=("Segoe UI", 26, "bold"),
        ).pack(side="left")
        tk.Label(sb, text="Hesap Planı Rehberi", bg=RENK["sidebar"],
                 fg=RENK["subtext"], font=("Segoe UI", 10)).grid(
            row=1, column=0, padx=16, pady=(0, 10), sticky="w")

        # Arama kutusu
        self._arama_var = tk.StringVar()
        self._arama_var.trace_add("write", self._aramayi_guncelle)
        arama = tk.Entry(
            sb, textvariable=self._arama_var,
            bg=RENK["entry_bg"], fg=RENK["text"],
            insertbackground=RENK["text"], relief="flat",
            font=("Segoe UI", 11),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
        )
        arama.grid(row=2, column=0, padx=10, pady=(0, 6), sticky="ew", ipady=6)
        arama.bind("<Return>", self._ilk_sonucu_sec)

        # Scrollable liste
        self._liste_canvas = tk.Canvas(sb, bg=RENK["sidebar"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(sb, orient="vertical", command=self._liste_canvas.yview)
        self._liste_ic = tk.Frame(self._liste_canvas, bg=RENK["sidebar"])
        self._liste_ic.bind(
            "<Configure>",
            lambda e: self._liste_canvas.configure(scrollregion=self._liste_canvas.bbox("all"))
        )
        self._liste_canvas.create_window((0, 0), window=self._liste_ic, anchor="nw")
        self._liste_canvas.configure(yscrollcommand=scrollbar.set)
        self._liste_canvas.grid(row=3, column=0, sticky="nsew")
        scrollbar.grid(row=3, column=1, sticky="ns")
        self._liste_canvas.bind_all(
            "<MouseWheel>",
            lambda e: self._liste_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

        self._btn(
            sb,
            "Hesap Planı Rehberi",
            self._rehberi_ac,
            RENK["btn_misc"],
            RENK["text"],
        ).grid(row=4, column=0, padx=10, pady=(8, 4), sticky="ew")

        self._btn(
            sb,
            "Özel Hesaplar",
            self._ozel_hesaplari_ac,
            RENK["btn_misc"],
            RENK["text"],
        ).grid(row=5, column=0, padx=10, pady=(0, 4), sticky="ew")

        self._stat_lbl = tk.Label(sb, bg=RENK["sidebar"], fg=RENK["subtext"],
                                   font=("Segoe UI", 10))
        self._stat_lbl.grid(row=6, column=0, pady=(0, 8))
        self._stat_guncelle()
        self._listeyi_doldur(self._repo.ara(""))

    # ── Ana Panel ─────────────────────────────────────────────────────────────

    def _kur_main(self) -> None:
        main = tk.Frame(self, bg=RENK["bg"])
        main.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        main.rowconfigure(2, weight=1)
        main.columnconfigure(0, weight=1)

        # Hesap kartı
        kart = tk.Frame(main, bg=RENK["card"], height=115)
        kart.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        kart.grid_propagate(False)
        kart.columnconfigure(1, weight=1)

        self._renk_bar = tk.Frame(kart, width=5, bg=RENK["accent"])
        self._renk_bar.grid(row=0, column=0, sticky="ns", padx=(8, 10), pady=8)

        ic = tk.Frame(kart, bg=RENK["card"])
        ic.grid(row=0, column=1, sticky="nsew", pady=8)
        ic.columnconfigure(0, weight=1)

        self._kod_lbl = tk.Label(ic, text="—", bg=RENK["card"], fg=RENK["text"],
                                  font=("Segoe UI", 30, "bold"), anchor="w")
        self._kod_lbl.grid(row=0, column=0, sticky="w")

        self._ad_lbl = tk.Label(ic, text="Bir hesap seçin veya kod girin",
                                 bg=RENK["card"], fg=RENK["subtext"],
                                 font=("Segoe UI", 13), anchor="w", wraplength=460)
        self._ad_lbl.grid(row=1, column=0, sticky="w")

        self._sinif_lbl = tk.Label(ic, text="", bg=RENK["card"],
                                    fg=RENK["subtext"], font=("Segoe UI", 10), anchor="w")
        self._sinif_lbl.grid(row=2, column=0, sticky="w")

        # Sağ taraf: kod girişi + sorgula
        sag = tk.Frame(kart, bg=RENK["card"])
        sag.grid(row=0, column=2, padx=10, pady=8)

        self._kod_entry = tk.Entry(
            sag, width=10, bg=RENK["entry_bg"], fg=RENK["text"],
            insertbackground=RENK["text"], relief="flat",
            font=("Segoe UI", 12),
            highlightthickness=1,
            highlightbackground=RENK["border"],
            highlightcolor=RENK["accent"],
        )
        self._kod_entry.pack(pady=(0, 6), ipady=5)
        self._kod_entry.bind("<Return>", lambda e: self._kodu_yukle())
        self._btn(sag, "Sorgula", self._kodu_yukle,
                  RENK["accent"], "#1e1e2e").pack()

        # Not başlığı
        not_bar = tk.Frame(main, bg=RENK["bg"])
        not_bar.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        tk.Label(not_bar, text="Notunuz", bg=RENK["bg"], fg=RENK["text"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self._durum_lbl = tk.Label(not_bar, text="", bg=RENK["bg"],
                                    fg=RENK["subtext"], font=("Segoe UI", 10))
        self._durum_lbl.pack(side="left", padx=8)

        # Not editörü
        not_frame = tk.Frame(main, bg=RENK["border"], padx=1, pady=1)
        not_frame.grid(row=2, column=0, sticky="nsew")
        not_frame.rowconfigure(0, weight=1)
        not_frame.columnconfigure(0, weight=1)

        self._not_text = tk.Text(
            not_frame, bg=RENK["card"], fg=RENK["text"],
            insertbackground=RENK["text"], relief="flat",
            font=("Segoe UI", 12), padx=12, pady=10,
            wrap="word",
            selectbackground=RENK["accent"],
            selectforeground="#1e1e2e",
        )
        not_sb = ttk.Scrollbar(not_frame, orient="vertical",
                               command=self._not_text.yview)
        self._not_text.configure(yscrollcommand=not_sb.set)
        self._not_text.grid(row=0, column=0, sticky="nsew")
        not_sb.grid(row=0, column=1, sticky="ns")

        # Butonlar
        btn_frame = tk.Frame(main, bg=RENK["bg"])
        btn_frame.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        btn_frame.columnconfigure(3, weight=1)

        self._btn(
            btn_frame,
            "  Kaydet / Güncelle  ",
            self._not_kaydet,
            RENK["btn_save"],
            "#1e1e2e",
        ).grid(row=0, column=0, padx=4, sticky="w")
        self._btn(
            btn_frame,
            "  Notu Sil  ",
            self._not_sil,
            RENK["btn_del"],
            "#1e1e2e",
        ).grid(row=0, column=1, padx=4, sticky="w")
        self._btn(
            btn_frame,
            "  Temizle  ",
            self._temizle,
            RENK["btn_misc"],
            RENK["text"],
        ).grid(row=0, column=2, padx=4, sticky="w")
        self._btn(
            btn_frame,
            "  Tüm Notlar  ",
            self._tum_notlari_ac,
            RENK["btn_misc"],
            RENK["text"],
        ).grid(row=0, column=4, padx=4, sticky="e")

    @staticmethod
    def _btn(parent, text: str, cmd, bg: str, fg: str) -> tk.Button:
        """Tekrar eden Button oluşturmayı tek yerde toplar."""
        return tk.Button(
            parent, text=text, command=cmd,
            bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
            relief="flat", font=("Segoe UI", 10), cursor="hand2",
            padx=8, pady=5,
        )

    # ── Arama ─────────────────────────────────────────────────────────────────

    def _aramayi_guncelle(self, *_) -> None:
        self._listeyi_doldur(self._repo.ara(self._arama_var.get()))
        self._liste_canvas.yview_moveto(0.0)

    def _listeyi_doldur(self, sonuclar: list[tuple[str, str]]) -> None:
        ozel_kodlar = {kod for kod, _, _ in self._repo.tum_ozel_hesaplar()}
        for w in self._liste_ic.winfo_children():
            w.destroy()
        for kod, ad in sonuclar:
            ozel = kod in ozel_kodlar
            renk = "#f9e2af" if ozel else SINIF_RENK.get(kod[0], RENK["subtext"])
            satir = tk.Frame(self._liste_ic, bg=RENK["sidebar"], cursor="hand2")
            satir.pack(fill="x", padx=4, pady=1)
            tk.Frame(satir, width=3, bg=renk).pack(side="left", fill="y")
            lbl = tk.Label(
                satir, text=f" {kod}  {ad}{' (Özel)' if ozel else ''}",
                bg=RENK["sidebar"], fg=RENK["text"],
                font=("Segoe UI", 11), anchor="w",
            )
            lbl.pack(side="left", fill="x", expand=True, ipady=3)
            for w in (satir, lbl):
                w.bind("<Button-1>", lambda e, k=kod: self._hesabi_sec(k))
                w.bind("<Enter>",    lambda e, f=satir: f.configure(bg=RENK["hover"]))
                w.bind("<Leave>",    lambda e, f=satir: f.configure(bg=RENK["sidebar"]))

    def _ilk_sonucu_sec(self, *_) -> None:
        sonuclar = self._repo.ara(self._arama_var.get())
        if sonuclar:
            self._hesabi_sec(sonuclar[0][0])

    # ── Hesap Yükleme ─────────────────────────────────────────────────────────

    def _hesabi_sec(self, kod: str) -> None:
        self._aktif_kod = kod
        self._kart_guncelle(kod, self._repo.hesap_adi(kod))
        self._not_yukle(kod)

    def _kodu_yukle(self) -> None:
        kod = self._kod_entry.get().strip()
        if not kod:
            return
        if not kod.isdigit():
            messagebox.showerror("Hata", "Hesap kodu yalnızca rakam içerebilir.")
            return
        ad = self._repo.hesap_adi(kod)
        if ad is None:
            messagebox.showerror("Bulunamadı",
                f"{kod} numaralı hesap resmi THSP'de tanımlı değildir.")
            return
        self._aktif_kod = kod
        self._kart_guncelle(kod, ad)
        self._not_yukle(kod)
        self._kod_entry.delete(0, "end")

    def _kart_guncelle(self, kod: str, ad: str) -> None:
        self._kod_lbl.configure(text=kod)
        ozel = self._repo.ozel_mi(kod)
        self._ad_lbl.configure(text=f"{ad}{' (Özel)' if ozel else ''}")
        if ozel:
            self._sinif_lbl.configure(text="Özel Hesap")
            self._renk_bar.configure(bg="#f9e2af")
        else:
            sinif = SINIF_ADI.get(kod[0], "")
            self._sinif_lbl.configure(text=f"{kod[0]}xx Sınıfı  •  {sinif}")
            self._renk_bar.configure(bg=SINIF_RENK.get(kod[0], RENK["subtext"]))

    def _not_yukle(self, kod: str) -> None:
        metin = self._repo.not_getir(kod)
        self._not_text.delete("1.0", "end")
        if metin:
            self._not_text.insert("1.0", metin)
            self._durum_lbl.configure(text="(Not mevcut)", fg=RENK["green"])
        else:
            self._durum_lbl.configure(text="(Not yok)", fg=RENK["subtext"])

    # ── Not İşlemleri ─────────────────────────────────────────────────────────

    def _not_kaydet(self) -> None:
        if not self._aktif_kod:
            messagebox.showwarning("Uyarı", "Önce bir hesap seçin.")
            return
        metin = self._not_text.get("1.0", "end").strip()
        if not metin:
            messagebox.showwarning("Uyarı", "Not boş olamaz.")
            return
        self._repo.not_kaydet(self._aktif_kod, metin)
        self._durum_lbl.configure(text="(Not mevcut)", fg=RENK["green"])
        self._stat_guncelle()
        messagebox.showinfo("Başarılı", f"{self._aktif_kod} için not kaydedildi.")

    def _not_sil(self) -> None:
        if not self._aktif_kod:
            messagebox.showwarning("Uyarı", "Önce bir hesap seçin.")
            return
        if not messagebox.askyesno("Onay",
                f"{self._aktif_kod} notunu silmek istediğinize emin misiniz?"):
            return
        if self._repo.not_sil(self._aktif_kod):
            self._not_text.delete("1.0", "end")
            self._durum_lbl.configure(text="(Not yok)", fg=RENK["subtext"])
            self._stat_guncelle()
            messagebox.showinfo("Başarılı", f"{self._aktif_kod} notu silindi.")
        else:
            messagebox.showwarning("Uyarı", "Silinecek not bulunamadı.")

    def _temizle(self) -> None:
        self._aktif_kod = None
        self._kod_lbl.configure(text="—")
        self._ad_lbl.configure(text="Bir hesap seçin veya kod girin")
        self._sinif_lbl.configure(text="")
        self._renk_bar.configure(bg=RENK["accent"])
        self._not_text.delete("1.0", "end")
        self._durum_lbl.configure(text="")

    def _rehberi_ac(self) -> None:
        RehberPencere(self, self._repo)

    def _ozel_hesaplari_ac(self) -> None:
        OzelHesapYonetimPencere(self, self._repo, self._ozel_hesap_penceresi_kapandi)

    def _ozel_hesap_penceresi_kapandi(self) -> None:
        self._aramayi_guncelle()
        self._stat_guncelle()

    def _tum_notlari_ac(self) -> None:
        TumNotlarPencere(self, self._repo.tum_notlar())

    def _stat_guncelle(self) -> None:
        self._stat_lbl.configure(
            text=f"{len(RESMI_THSP)} hesap  •  {self._repo.not_sayisi()} not")


if __name__ == "__main__":
    App().mainloop()