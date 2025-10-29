# models.py
from sqlalchemy import Column, Integer, String, Text
from database import Base

class CustomsCatalog(Base):
    __tablename__ = "customs_catalog"

    id = Column(Integer, primary_key=True, index=True)
    Endkunde = Column(Text)
    Brand = Column(Text)
    Lieferant = Column(Text)
    Artikel_ASIN = Column("Artikel ASIN#", Text)
    Zolltarifnummer = Column("Zolltarifnummer - HS Code", Text)
    Zollsatz = Column(Text)
    Beschreibung_Zoll_DE = Column("Beschreibung Zoll DE", Text)
    Verwendungszweck_Material = Column("Verwendungszweck + Material", Text)
    Beschreibung_Zoll_ENG = Column("Beschreibung Zoll ENG", Text)
