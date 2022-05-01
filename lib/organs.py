import json
import logging
import os

from jinja2 import Environment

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
    logging.info("Retrieve Organs")
    organs = []
    for filename in os.listdir(ORGAN_FOLDER):
        f = os.path.join(ORGAN_FOLDER, filename)
        if not os.path.isfile(f):
            continue
        with open(f, encoding="utf-8") as jsonfile:
            json_content = json.load(jsonfile)
            organs.append(json_content)
    return organs


def generate_organs(env: Environment, organs: dict, organ_type: str, actors):
    """_summary_

    Args:
        env (Environment): _description_
        organs (_type_): _description_
        organ_type (_type_): CIRCONSCRIPTION, PARPOL, etc.
    """
    logging.info("Parsing Circonscriptions")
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
    filtered_organs = [
        organ
        for organ in organs
        if organ["organe"]["codeType"] == organ_type
        and (
            not "legislature" in organ["organe"].keys()
            or organ["organe"]["legislature"] == "15"
        )
    ]
    filtered_organs = sorted(filtered_organs, key=lambda d: d["organe"]["libelle"])
    for organ in filtered_organs:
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
                        and "election" in mandat.keys() and mandat["election"].get("refCirconscription")
                        == organ["organe"]["uid"]
                        or mandat["organes"]["organeRef"] == organ["organe"]["uid"]
                    ]
                )
                > 0
            ],
        )
        # print(json_content['organe']['libelle'])
        with open(
            f"{OUTPUT_DETAIL}/{organ['organe']['uid']}.html",
            "w",
            encoding="utf-8",
        ) as chap_page:
            chap_page.write(page_organ)
    # print(json_content["organe"]["uid"])

    # order by libelleAbrege
    template_organes = env.get_template(TEMPLATE_INDEX)
    page = template_organes.render(
        organs=filtered_organs, organ_type=organ_type.lower()
    )
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)
