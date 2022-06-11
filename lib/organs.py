import json
import logging
import os
from turtle import pd

import pandas as pd
from jinja2 import Environment
from numpy import append

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


ORGAN_FOLDER = os.path.join("_opendata", "organe")

# CIRCONSCRIPTION
# PARPOL
# GE - Groupe d'Etude
# MISINFOPRE
# GP - Groupe Parlemenntaire
# COMPRE
# GEVI - Groupe d'études à vocation internationale
# GA - Groupe d'Amitié


def get_organs():
    logger.info("Retrieve Organs")
    organs = []
    for filename in os.listdir(ORGAN_FOLDER):
        f = os.path.join(ORGAN_FOLDER, filename)
        if not os.path.isfile(f):
            continue
        with open(f, encoding="utf-8") as jsonfile:
            json_content = json.load(jsonfile)
            organ_row = [
                json_content["organe"]["uid"],
                json_content["organe"]["codeType"],
                json_content["organe"]["libelle"],
                json_content["organe"]["libelleEdition"],
                json_content["organe"]["libelleAbrege"],
                json_content["organe"]["libelleAbrev"],
                json_content["organe"]["viMoDe"]["dateDebut"],
                json_content["organe"]["viMoDe"]["dateAgrement"],
                json_content["organe"]["viMoDe"]["dateFin"],
                json_content["organe"]["organeParent"],
                json_content["organe"].get("chambre", None),
                json_content["organe"].get("regime", None),
                json_content["organe"].get("legislature", None),
                json_content["organe"].get("numero", None),
            ]
            if "lieu" in json_content["organe"]:
                organ_row += [
                    json_content["organe"]["lieu"]["region"]["type"],
                    json_content["organe"]["lieu"]["region"]["libelle"],
                    json_content["organe"]["lieu"]["departement"]["codeNatureDep"],
                    json_content["organe"]["lieu"]["departement"]["code"],
                    json_content["organe"]["lieu"]["departement"]["libelle"],
                ]

            else:
                organ_row += [None] * 5
            organs.append(organ_row)

    df_organs = pd.DataFrame.from_records(
        organs,
        columns=[
            "uid",
            "codeType",
            "libelle",
            "libelleEdition",
            "libelleAbrege",
            "libelleAbrev",
            "viMoDe_dateDebut",
            "viMoDe_dateAgrement",
            "viMoDe_dateFin",
            "organeParent",
            "chambre",
            "regime",
            "legislature",
            "numero",
            "lieu_region_type",
            "lieu_region_libelle",
            "lieu_departement_codeNatureDep",
            "lieu_departement_code",
            "lieu_departement_libelle",
        ],
    )
    df_organs.set_index("uid")
    return df_organs


def generate_organs(env: Environment, organs: pd.DataFrame, organ_type: str, actors):
    """

    Args:
        env (Environment): _description_
        organs (pd.DataFrame): _description_
        organ_type (str):  CIRCONSCRIPTION, PARPOL, etc.
        actors (_type_): _description_
    """
    logger.info("Parsing Circonscriptions")
    TEMPLATE_INDEX = f"{organ_type.lower()}/index.html"
    TEMPLATE_DETAIL = f"{organ_type.lower()}/detail.html"

    OUTPUT_INDEX = f"site/{organ_type.lower()}/index.html"
    OUTPUT_DETAIL = f"site/{organ_type.lower()}"

    if not os.path.exists(f"templates/{organ_type.lower()}"):
        # Create a new directory because it does not exist
        os.makedirs(f"templates/{organ_type.lower()}")
    if not os.path.exists(f"site/{organ_type.lower()}"):
        # Create a new directory because it does not exist
        os.makedirs(f"site/{organ_type.lower()}")

    template_organ = env.get_template(TEMPLATE_DETAIL)
    filtered_organs = organs[
        (organs["codeType"] == organ_type) & (organs["legislature"].isin([None, "15"]))
    ]
    sorted_filtered_organs = filtered_organs.sort_values(by=["libelle"])
    for organ in sorted_filtered_organs.to_dict("records"):
        page_organ = template_organ.render(
            organ=organ,
            actors=[
                actor
                for actor in actors
                if len(
                    [
                        mandat
                        for mandat in actor["acteur"]["mandats"]["mandat"]
                        if organ_type == "CIRCONSCRIPTION"
                        and "election" in mandat.keys()
                        and mandat["election"].get("refCirconscription") == organ["uid"]
                        or mandat["organes"]["organeRef"] == organ["uid"]
                    ]
                )
                > 0
            ],
        )
        # print(json_content['organe']['libelle'])
        with open(
            f"{OUTPUT_DETAIL}/{organ['uid']}.html",
            "w",
            encoding="utf-8",
        ) as chap_page:
            chap_page.write(page_organ)
    # print(json_content["organe"]["uid"])

    # order by libelleAbrege
    template_organes = env.get_template(TEMPLATE_INDEX)
    page = template_organes.render(
        organs=sorted_filtered_organs.to_dict("records"), organ_type=organ_type.lower()
    )
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)
