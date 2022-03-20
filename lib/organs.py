import json
import logging
import os

from jinja2 import Environment

ORGAN_FOLDER = os.path.join("_opendata", "organe")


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


def generate_organs(env: Environment, organs: dict, type: str):
    """_summary_

    Args:
        env (Environment): _description_
        organs (_type_): _description_
        type (_type_): CIRCONSCRIPTION, PARPOL, etc.
    """
    logging.info("Parsing Circonscriptions")
    TEMPLATE_INDEX = f"{type.lower()}/index.html"
    TEMPLATE_DETAIL = f"{type.lower()}/detail.html"

    OUTPUT_INDEX = f"site/{type.lower()}/index.html"
    OUTPUT_DETAIL = f"site/{type.lower()}"

    
    if not os.path.exists(f"templates/{type.lower()}"):
        # Create a new directory because it does not exist 
        os.makedirs(f"templates/{type.lower()}")
    if not os.path.exists(f"site/{type.lower()}"):
        # Create a new directory because it does not exist 
        os.makedirs(f"site/{type.lower()}")


    template_organ = env.get_template(TEMPLATE_DETAIL)
    for organ in [
        organ
        for organ in organs
        if organ["organe"]["codeType"] == type
        and (not "legislature" in organ["organe"].keys() or organ["organe"]["legislature"] == "15")
    ]:
        page_organ = template_organ.render(organ=organ)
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
    page = template_organes.render(organs=organs)
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)
