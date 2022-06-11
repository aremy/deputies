""" Actors
"""
import json
import logging
import os

import pandas as pd
from jinja2 import Environment

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

ACTOR_FOLDER = os.path.join("_opendata", "acteur")
TEMPLATE_INDEX = "actors/index.html"
TEMPLATE_LIST = "actors/table.html"
TEMPLATE_DETAIL = "actors/detail.html"

OUTPUT_INDEX = "site/index.html"
OUTPUT_LIST = "site/table.html"
OUTPUT_DETAIL = "site/actors"

if not os.path.exists("templates/actors"):
    # Create a new directory because it does not exist
    os.makedirs("templates/actors")
if not os.path.exists(OUTPUT_DETAIL):
    # Create a new directory because it does not exist
    os.makedirs(OUTPUT_DETAIL)


from sqlalchemy import create_engine, func, sql
from sqlalchemy.orm import sessionmaker, aliased
from generated_classes import ACTOR, SCRUTIN, MANDAT, t_MANDAT_ORGANES, ORGAN

# engine = create_engine("sqlite:///deputies.db", echo=True, future=True)
engine = create_engine("sqlite:///deputies.db")

Session = sessionmaker(bind=engine)
session = Session()

def get_votes_foragainst(
    df_votes: pd.DataFrame, actor_id: str, filter_type: str
) -> dict:
    """Get the list of votes of a given type for a given actor

    Args:
        df_votes (pd.DataFrame): pandas dataframe with all the votes
        actor_id (str): id of the actor whose votes are filtered
        filter_type (str): POUR, CONTRE, etc. (values coming from opendata)

    Returns:
        dict: Details of votes for this filter_type
    """

    result = df_votes[(df_votes["acteurRef"] == actor_id)]
    if filter_type:
        result = result[result["type"] == filter_type]
    return result
    # return df_votes[
    #    (df_votes["acteurRef"] == actor_id) & (df_votes["type"] == filter_type)
    # ]


def get_votes_missed(df_votes: pd.DataFrame, actor_id: str) -> dict:
    """Get the list of votes of a given type for a given actor

    Args:
        df_votes (pd.DataFrame): pandas dataframe with all the votes
        actor_id (str): id of the actor whose votes are filtered
        filter_type (str): POUR, CONTRE, etc. (values coming from opendata)

    Returns:
        dict: Details of votes for this filter_type
    """
    """
    result = (df_votes.groupby(by="scrutin")[
        (df_votes["acteurRef"] == actor_id)]
    )
    """
    result = {}
    # test = pd.DataFrame([{"a":"test", "b":1},{"a":"test", "b":2},{"a":"test2", "b": 25}, {"a":"test2", "b":4}])
    # groups = test.groupby(by=["a"])
    # groups.filter(lambda g: (g['b'] != 25).all())["a"].unique()

    return result


def get_heatmap_votes(
    df_votes: pd.DataFrame, actor_id: str, filter_type: str = None
) -> dict:
    entries = (
        get_votes_foragainst(df_votes, actor_id, filter_type)
        .groupby("date")
        .size()
        .reset_index(name="count")
    )

    entries["date"] = pd.to_datetime(entries["date"])
    entries["date"] = (entries["date"] - pd.Timestamp("1970-01-01")) // pd.Timedelta(
        "1s"
    )
    # entries = entries.set_index("date").to_dict("records")

    result = pd.DataFrame(
        [entries["count"].tolist()], columns=entries["date"], index=None
    ).to_dict(orient="records")

    if len(result) > 0:
        result = result[0]
    else:
        result = {}
    return result


def get_grouped_votes_foragainst(
    df_votes: pd.DataFrame, actor_id: str, filter_type: str = None
) -> dict:
    return (
        get_votes_foragainst(df_votes, actor_id, filter_type)
        .groupby("date")
        .size()
        .reset_index(name="count")
        .rename(columns={"date": "t", "count": "y"})
        .to_dict("records")
    )


def sanitize_string(input_string):
    return input_string if isinstance(input_string, str) else None


df_votes = None


def generate_actors(env: Environment, con, reset = False):
    """ Read json and insert into db if reset = true

    Args:
        env (Environment): _description_
        con (_type_): _description_
        reset (bool, optional): TODO: remove, calling method should do the test. Defaults to False.
    """
    if reset:
        logging.info("Parsing Actors")

        actors = []
        actor_addresses = []
        actor_mandats = []
        mandat_organes = []
    
        for filename in os.listdir(ACTOR_FOLDER):
            f = os.path.join(ACTOR_FOLDER, filename)
            if not os.path.isfile(f):
                continue
            with open(f, encoding="utf-8") as jsonfile:
                json_content = json.load(jsonfile)

                actor_row = [
                    json_content["acteur"]["uid"]["#text"],
                    json_content["acteur"]["etatCivil"]["ident"]["civ"],
                    json_content["acteur"]["etatCivil"]["ident"]["prenom"],
                    json_content["acteur"]["etatCivil"]["ident"]["nom"],
                    json_content["acteur"]["etatCivil"]["ident"]["alpha"],
                    json_content["acteur"]["etatCivil"]["ident"]["trigramme"],
                    json_content["acteur"]["etatCivil"]["infoNaissance"]["dateNais"],
                    sanitize_string(
                        json_content["acteur"]["etatCivil"]["infoNaissance"]["villeNais"]
                    ),
                    sanitize_string(
                        json_content["acteur"]["etatCivil"]["infoNaissance"]["depNais"]
                    ),
                    sanitize_string(
                        json_content["acteur"]["etatCivil"]["infoNaissance"]["paysNais"]
                    ),
                    sanitize_string(json_content["acteur"]["etatCivil"]["dateDeces"]),
                    sanitize_string(json_content["acteur"]["profession"]["libelleCourant"]),
                    sanitize_string(
                        json_content["acteur"]["profession"]["socProcINSEE"]["catSocPro"]
                    ),
                    sanitize_string(
                        json_content["acteur"]["profession"]["socProcINSEE"]["famSocPro"]
                    ),
                    json_content["acteur"]["uri_hatvp"],
                ]
                actors.append(actor_row)
                # print(json_content["acteur"]["uid"])
                json_actor_addresses = json_content["acteur"]["adresses"]["adresse"]
                if isinstance(json_actor_addresses, list):
                    for address in json_actor_addresses or []:

                        actor_addresses.append(
                            [
                                address.get("uid"),
                                json_content["acteur"]["uid"]["#text"],
                                address.get("type"),
                                address.get("libelle"),
                                address.get("poids"),
                                address.get("adresseDeRattachement"),
                                address.get("intitule"),
                                address.get("numeroRue"),
                                address.get("nomRue"),
                                address.get("complementAdresse"),
                                address.get("codePostal"),
                                address.get("ville"),
                                address.get("valElec"),
                            ]
                        )

                else:

                    actor_addresses.append(
                        [
                            json_actor_addresses.get("uid"),
                            json_content["acteur"]["uid"]["#text"],
                            json_actor_addresses.get("type"),
                            json_actor_addresses.get("libelle"),
                            json_actor_addresses.get("poids"),
                            json_actor_addresses.get("adresseDeRattachement"),
                            json_actor_addresses.get("intitule"),
                            json_actor_addresses.get("numeroRue"),
                            json_actor_addresses.get("nomRue"),
                            json_actor_addresses.get("complementAdresse"),
                            json_actor_addresses.get("codePostal"),
                            json_actor_addresses.get("ville"),
                            json_actor_addresses.get("valElec"),
                        ]
                    )

                for mandat in json_content["acteur"]["mandats"]["mandat"]:
                    actor_mandats_row = [
                        mandat["uid"],
                        mandat["acteurRef"],
                        mandat.get("legislature"),
                        mandat.get("typeOrgane"),
                        mandat.get("dateDebut"),
                        mandat.get("datePublication"),
                        mandat.get("dateFin"),
                        mandat.get("preseance"),
                        mandat.get("nominPrincipale"),
                        mandat.get("infosQualite").get("codeQualite"),
                        mandat.get("infosQualite").get("libQualite"),
                        mandat.get("infosQualite").get("libQualiteSex"),
                        mandat.get("chambre"),
                    ]
                    if "election" in mandat.keys():
                        actor_mandats_row += [
                            mandat.get("election").get("lieu").get("region"),
                            mandat.get("election").get("lieu").get("regionType"),
                            mandat.get("election").get("lieu").get("departement"),
                            mandat.get("election").get("lieu").get("numDepartement"),
                            mandat.get("election").get("lieu").get("numCirco"),
                            mandat.get("election").get("causeMandat"),
                            mandat.get("election").get("refCirconscription"),
                        ]
                    else:
                        actor_mandats_row += [None] * 7
                    if "mandature" in mandat.keys():
                        actor_mandats_row += [
                            mandat.get("mandature").get("datePriseFonction"),
                            mandat.get("mandature").get("causeFin"),
                            mandat.get("mandature").get("premiereElection"),
                            mandat.get("mandature").get("placeHemicycle"),
                            mandat.get("mandature").get("mandatRemplaceRef"),
                        ]
                    else:
                        actor_mandats_row += [None] * 5

                    actor_mandats.append(actor_mandats_row)

                    mandat_organeref = mandat.get("organes").get("organeRef")
                    if isinstance(mandat_organeref, list):
                        for mandat_organe in mandat_organeref:
                            mandat_organes.append([mandat["uid"], mandat_organe])
                    else:
                        mandat_organes.append([mandat["uid"], mandat_organeref])

        df_actors = pd.DataFrame.from_records(
            actors,
            columns=[
                "uid",
                "etatCivil_ident_civ",
                "etatCivil_ident_prenom",
                "etatCivil_ident_nom",
                "etatCivil_ident_alpha",
                "etatCivil_ident_trigramme",
                "etatCivil_infoNaissance_dateNais",
                "etatCivil_infoNaissance_villeNais",
                "etatCivil_infoNaissance_depNais",
                "etatCivil_infoNaissance_paysNais",
                "etatCivil_dateDeces",
                "profession_libelleCourant",
                "profession_socProcINSEE_catSocPro",
                "profession_socProcINSEE_famSocPro",
                "uri_hatvp",
            ],
        )

        df_actors.to_sql("ACTORS", con, if_exists="append", index=False)
        df_actor_addresses = pd.DataFrame.from_records(
            actor_addresses,
            columns=[
                "uid",
                "actor",
                "typeAdresse",
                "typeAdresseLibelle",
                "poids",
                "adresseDeRattachement",
                "intitule",
                "numeroRue",
                "nomRue",
                "complementAdresse",
                "codePostal",
                "ville",
                "valElec",
            ],
        )
        df_actor_addresses.to_sql("ACTOR_ADDRESSES", con, if_exists="append", index=False)
        df_mandats = pd.DataFrame.from_records(
            actor_mandats,
            columns=[
                "uid",
                "actor",
                "legislature",
                "typeOrgane",
                "dateDebut",
                "datePublication",
                "dateFin",
                "preseance",
                "nominPrincipale",
                "infosQualite_codeQualite",
                "infosQualite_libQualite",
                "infosQualite_libQualiteSex",
                "chambre",
                "election_lieu_region",
                "election_lieu_regionType",
                "election_lieu_departement",
                "election_lieu_numDepartement",
                "election_lieu_numCirco",
                "election_causeMandat",
                "election_refCirconscription",
                "mandature_datePriseFonction",
                "mandature_causeFin",
                "mandature_premiereElection",
                "mandature_placeHemicycle",
                "mandature_mandatRemplaceRef",
            ],
        )
        df_mandats.to_sql("MANDATS", con, if_exists="append", index=False)

        df_mandat_organes = pd.DataFrame.from_records(
            mandat_organes, columns=["uid", "organeRef"]
        )
        df_mandat_organes.to_sql("MANDAT_ORGANES", con, if_exists="append", index=False)
        
    return


def filter_votes(uid, d_scrutin_actor_count, key_label):
    result = d_scrutin_actor_count.loc[
            (d_scrutin_actor_count["acteurRef"] == uid)
            & (d_scrutin_actor_count["type"] == key_label)
        ]
    return result.iloc[0]["count_1"] if len(result.index) > 0 else 0
    


def generate_actors_index(env, con):
    
    df_actors = pd.read_sql(
        session.query(ACTOR, MANDAT, ORGAN)
        .select_from(ACTOR)
        .join(MANDAT)
        .join(t_MANDAT_ORGANES)
        .join(
            ORGAN,
            ORGAN.uid == t_MANDAT_ORGANES.columns["organeRef"]
            and (ORGAN.legislature == sql.null or ORGAN.legislature == 15),
        )
        .join(
            test :=aliased(ORGAN),
            test.uid == MANDAT.election_refCirconscription,
            isouter=True,
        )
        .statement,
        session.bind,
    )
    print(session.query(ACTOR, MANDAT, ORGAN)
        .select_from(ACTOR)
        .join(MANDAT)
        .join(t_MANDAT_ORGANES)
        .join(
            ORGAN,
            ORGAN.uid == t_MANDAT_ORGANES.columns["organeRef"]
            and (ORGAN.legislature == sql.null or ORGAN.legislature == 15),
        )
        .join(
            test := aliased(ORGAN),
            test.uid == MANDAT.election_refCirconscription,
            isouter=True,
        )
        .statement)
    d_scrutin_actor_count = pd.read_sql(
        session.query(SCRUTIN.acteurRef, SCRUTIN.type, func.count(SCRUTIN.acteurRef))
        .group_by(SCRUTIN.acteurRef)
        .group_by(SCRUTIN.type)
        .statement,
        session.bind,
    )
    
    template = env.get_template(TEMPLATE_INDEX)
    page = template.render(actors=df_actors.to_dict("records"))
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)

    """ need to compute pours/contre
    """
    
    # todo: stats to be saved in db to avoid recomputing?
    df_actors["pours"] = df_actors["uid"].apply(lambda uid: filter_votes(uid, d_scrutin_actor_count, "POUR"))
    df_actors["contres"] = df_actors["uid"].apply(lambda uid: filter_votes(uid, d_scrutin_actor_count, "CONTRE"))
    df_actors["abstentions"] = df_actors["uid"].apply(lambda uid: filter_votes(uid, d_scrutin_actor_count, "ABSTENTION"))
    df_actors["nonVotants"] = df_actors["uid"].apply(lambda uid: filter_votes(uid, d_scrutin_actor_count, "NON_VOTANT"))

    template = env.get_template(TEMPLATE_LIST)
    page = template.render(actors=df_actors.to_dict("records"))
    with open(OUTPUT_LIST, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)
    

    #global df_votes

    df_votes = pd.read_sql(session.query(SCRUTIN).statement, session.bind)

    template_actor = env.get_template(TEMPLATE_DETAIL)
    for uid, actor in df_actors.groupby('uid'):
        #print(uid)
        parpol = actor[actor["codeType"] == "PARPOL"]["libelle"]
        gp = actor[actor["codeType"] == "GP"]["libelle"]
        
        page_actor = template_actor.render(
            actor=actor[actor["election_refCirconscription"].notnull()].iloc[0],
            parpol=parpol,
            gp=gp,
            allvotes=get_heatmap_votes(
                df_votes, uid
            ),
            votes=[
                {
                    "label": "Pour",
                    "data": get_grouped_votes_foragainst(
                        df_votes, uid, "POUR"
                    ),
                    "borderColor": "#43a047",
                    "backgroundColor": "#43a047",
                    "borderWidth": 1,
                    "fill": "false",
                },
                {
                    "label": "Contre",
                    "data": get_grouped_votes_foragainst(
                        df_votes, uid, "CONTRE"
                    ),
                    "borderColor": "#e53935",
                    "backgroundColor": "#e53935",
                    "borderWidth": 1,
                    "fill": "false",
                },
                {
                    "label": "Non Votant",
                    "data": get_grouped_votes_foragainst(
                        df_votes,
                        uid,
                        "NON_VOTANT",
                    ),
                    "borderColor": "#212121",
                    "backgroundColor": "#212121",
                    "borderWidth": 1,
                    "fill": "false",
                },
                {
                    "label": "Abstention",
                    "data": get_grouped_votes_foragainst(
                        df_votes,
                        uid,
                        "ABSTENTION",
                    ),
                    "borderColor": "#607d8b",
                    "backgroundColor": "#607d8b",
                    "borderWidth": 1,
                    "fill": "false",
                },
            ],
        )
        with open(
            f"{OUTPUT_DETAIL}/{uid}.html",
            "w",
            encoding="utf-8",
        ) as chap_page:
            chap_page.write(page_actor)
    return df_actors
