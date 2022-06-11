import logging
import sqlite3 as sl

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def init_db(reset = False):
    con = sl.connect("deputies.db")
    if reset:
        with con:
            for table in ["SCRUTINS", "ORGANS", "MANDAT_ORGANES", "MANDATS", "ACTOR_ADDRESSES", "ACTORS"]:
                try:
                    con.execute(f"DROP TABLE {table}")
                except Exception as e:
                    logger.error(e)
                    pass

        try:
            with con:
                con.execute(
                    """
                CREATE TABLE ACTORS (
                    uid TEXT NOT NULL PRIMARY KEY,
                    etatCivil_ident_civ TEXT,
                    etatCivil_ident_prenom TEXT,
                    etatCivil_ident_nom TEXT,
                    etatCivil_ident_alpha TEXT,
                    etatCivil_ident_trigramme TEXT,
                    etatCivil_infoNaissance_dateNais TEXT,
                    etatCivil_infoNaissance_villeNais TEXT,
                    etatCivil_infoNaissance_depNais TEXT,
                    etatCivil_infoNaissance_paysNais TEXT,
                    etatCivil_dateDeces TEXT,
                    profession_libelleCourant TEXT,
                    profession_socProcINSEE_catSocPro TEXT,
                    profession_socProcINSEE_famSocPro TEXT,
                    uri_hatvp TEXT
                    
                );
                """
                )
                
                con.execute("""
                CREATE INDEX "ix_ACTORS_index" ON "ACTORS" ("uid");
                """)
                con.execute(
                    """
                CREATE TABLE ACTOR_ADDRESSES (
                    uid TEXT NOT NULL PRIMARY KEY,
                    actor INTEGER REFERENCES ACTORS(uid),
                    typeAdresse TEXT,
                    typeAdresseLibelle TEXT,
                    poids TEXT,
                    adresseDeRattachement TEXT,
                    intitule TEXT,
                    numeroRue TEXT,
                    nomRue TEXT,
                    complementAdresse TEXT,
                    codePostal TEXT,
                    ville TEXT,
                    valElec TEXT
                );""")

                con.execute("""
                CREATE TABLE MANDATS (
                    uid TEXT NOT NULL PRIMARY KEY,
                    actor TEXT REFERENCES ACTORS(uid),
                    legislature TEXT,
                    typeOrgane TEXT,
                    dateDebut TEXT,
                    datePublication TEXT,
                    dateFin TEXT,
                    preseance TEXT,
                    nominPrincipale TEXT,
                    infosQualite_codeQualite TEXT,
                    infosQualite_libQualite TEXT,
                    infosQualite_libQualiteSex TEXT,
                    
                    chambre TEXT,
                    election_lieu_region TEXT,
                    election_lieu_regionType TEXT,
                    election_lieu_departement TEXT,
                    election_lieu_numDepartement TEXT,
                    election_lieu_numCirco TEXT,
                    election_causeMandat TEXT,
                    election_refCirconscription TEXT REFERENCES ORGANS(uid),

                    mandature_datePriseFonction TEXT,
                    mandature_causeFin TEXT,
                    mandature_premiereElection TEXT,
                    mandature_placeHemicycle TEXT,
                    mandature_mandatRemplaceRef TEXT REFERENCES MANDATS(uid)

                );""")

                con.execute("""
                CREATE INDEX "ix_MANDATS_index" ON "MANDATS" ("uid");
                """)

                # TODO: missing:
                """
                
                    
                    chambre TEXT,
                    election_lieu_region TEXT,
                    election_lieu_regionType TEXT,
                    election_lieu_departement TEXT,
                    election_lieu_numDepartement TEXT,
                    election_lieu_numCirco TEXT,
                    election_causeMandat TEXT,
                    election_refCirconscription TEXT REFERENCES ORGANS(uid),

                    mandature_datePriseFonction TEXT,
                    mandature_causeFin TEXT,
                    mandature_premiereElection TEXT,
                    mandature_placeHemicycle TEXT,
                    mandature_mandatRemplaceRef TEXT REFERENCES MANDATS(uid)

                    suppleants - 1..n manque exemple
                    collaborateurs - 1.n
                    
                            qualite TEXT,
                            prenom TEXT,
                            nom TEXT,
                            dateDebut TEXT,
                            dateFin TEXT
                """
                con.execute("""
                CREATE TABLE MANDAT_ORGANES(
                    uid TEXT REFERENCES MANDATS(uid),
                    organeRef TEXT REFERENCES ORGANS(uid)
                );""")

                con.execute("""
                    CREATE TABLE "ORGANS" (
                        "uid" TEXT NOT NULL PRIMARY KEY,
                        "codeType" TEXT,
                        "libelle" TEXT,
                        "libelleEdition" TEXT,
                        "libelleAbrege" TEXT,
                        "libelleAbrev" TEXT,
                        "viMoDe_dateDebut" TEXT,
                        "viMoDe_dateAgrement" TEXT,
                        "viMoDe_dateFin" TEXT,
                        "organeParent" TEXT,
                        "chambre" TEXT,
                        "regime" TEXT,
                        "legislature" TEXT,
                        "numero" TEXT,
                        "lieu_region_type" TEXT,
                        "lieu_region_libelle" TEXT,
                        "lieu_departement_codeNatureDep" TEXT,
                        "lieu_departement_code" TEXT,
                        "lieu_departement_libelle" TEXT
                    );""")

                con.execute("""
                CREATE INDEX "ix_ORGANS_index" ON "ORGANS" ("uid");
                """)
                con.execute("""
                CREATE TABLE "SCRUTINS" (
                    "index" INTEGER NOT NULL PRIMARY KEY,
                    "uid" TEXT NOT NULL,
                    "date" TEXT,
                    "type" TEXT,
                    "acteurRef" TEXT REFERENCES ACTORS(uid),
                    "mandatRef" TEXT REFERENCES MANDATS(uid),
                    "causePositionVote" TEXT
                );""")

                con.execute("""
                CREATE INDEX "ix_SCRUTINS_index"ON "SCRUTINS" ("index");
                """)
        except Exception as e:
            logger.error(e)
            logger.error("Tables already existing")
            pass
    

    return con

"""
sql = 'INSERT INTO USER (id, name, age) values(?, ?, ?)'
data = [
    (1, 'Alice', 21),
    (2, 'Bob', 22),
    (3, 'Chris', 23)
]
with con:
    con.executemany(sql, data)

with con:
    data = con.execute("SELECT * FROM USER WHERE age <= 22")
    for row in data:
        print(row)
"""
