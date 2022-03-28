""" Actors
"""
import logging
import os
import json
from jinja2 import Environment
import pandas as pd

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


def generate_actors(env: Environment, df_votes: pd.DataFrame, organs: dict):
    logging.info("Parsing Actors")
    actors = []

    parpols = [organ for organ in organs if organ["organe"]["codeType"] == "PARPOL"]

    template_actor = env.get_template(TEMPLATE_DETAIL)
    for filename in os.listdir(ACTOR_FOLDER):
        f = os.path.join(ACTOR_FOLDER, filename)
        if not os.path.isfile(f):
            continue
        with open(f, encoding="utf-8") as jsonfile:
            json_content = json.load(jsonfile)
            # Add count of each vote

            json_content["pours"] = len(
                df_votes[
                    (df_votes["acteurRef"] == json_content["acteur"]["uid"]["#text"])
                    & (df_votes["type"] == "POUR")
                ].index
            )
            json_content["contres"] = len(
                df_votes[
                    (df_votes["acteurRef"] == json_content["acteur"]["uid"]["#text"])
                    & (df_votes["type"] == "CONTRE")
                ].index
            )
            json_content["abstentions"] = len(
                df_votes[
                    (df_votes["acteurRef"] == json_content["acteur"]["uid"]["#text"])
                    & (df_votes["type"] == "ABSTENTION")
                ].index
            )
            json_content["nonVotants"] = len(
                df_votes[
                    (df_votes["acteurRef"] == json_content["acteur"]["uid"]["#text"])
                    & (df_votes["type"] == "NON_VOTANT")
                ].index
            )

            parpol_id = [
                mandat["organes"]["organeRef"]
                for mandat in json_content["acteur"]["mandats"]["mandat"]
                if mandat["typeOrgane"] == "PARPOL"
            ][0]
            json_content["parpol"] = [
                parpol for parpol in parpols if parpol["organe"]["uid"] == parpol_id
            ][0]

            for mandat in json_content["acteur"]["mandats"]["mandat"]:
                mandat["organ"] = [
                    organ
                    for organ in organs
                    if organ["organe"]["uid"] == mandat["organes"]["organeRef"]
                ]
                if len(mandat["organ"]) == 0:
                    print(mandat["organes"]["organeRef"])
                else:
                    mandat["organ"] = mandat["organ"][0]

            actors.append(json_content)

            page_actor = template_actor.render(
                actor=json_content,
                votes=[
                    {
                        "label": "Pour",
                        "data": df_votes[
                            (
                                df_votes["acteurRef"]
                                == json_content["acteur"]["uid"]["#text"]
                            )
                            & (df_votes["type"] == "POUR")
                        ]
                        .groupby("date")
                        .size()
                        .reset_index(name="count")
                        .rename(columns={"date": "t", "count": "y"})
                        .to_dict("records"),
                        "borderColor": "#43a047",
                        "backgroundColor": "#43a047",
                        "borderWidth": 1,
                        "fill": "false",
                    },
                    {
                        "label": "Contre",
                        "data": df_votes[
                            (
                                df_votes["acteurRef"]
                                == json_content["acteur"]["uid"]["#text"]
                            )
                            & (df_votes["type"] == "CONTRE")
                        ]
                        .groupby("date")
                        .size()
                        .reset_index(name="count")
                        .rename(columns={"date": "t", "count": "y"})
                        .to_dict("records"),
                        "borderColor": "#e53935",
                        "backgroundColor": "#e53935",
                        "borderWidth": 1,
                        "fill": "false",
                    },
                    {
                        "label": "Non Votant",
                        "data": df_votes[
                            (
                                df_votes["acteurRef"]
                                == json_content["acteur"]["uid"]["#text"]
                            )
                            & (df_votes["type"] == "NON_VOTANT")
                        ]
                        .groupby("date")
                        .size()
                        .reset_index(name="count")
                        .rename(columns={"date": "t", "count": "y"})
                        .to_dict("records"),
                        "borderColor": "#212121",
                        "backgroundColor": "#212121",
                        "borderWidth": 1,
                        "fill": "false",
                    },
                    {
                        "label": "Abstention",
                        "data": df_votes[
                            (
                                df_votes["acteurRef"]
                                == json_content["acteur"]["uid"]["#text"]
                            )
                            & (df_votes["type"] == "ABSTENTION")
                        ]
                        .groupby("date")
                        .size()
                        .reset_index(name="count")
                        .rename(columns={"date": "t", "count": "y"})
                        .to_dict("records"),
                        "borderColor": "#607d8b",
                        "backgroundColor": "#607d8b",
                        "borderWidth": 1,
                        "fill": "false",
                    },
                ],
            )
            with open(
                f"{OUTPUT_DETAIL}/{json_content['acteur']['uid']['#text']}.html",
                "w",
                encoding="utf-8",
            ) as chap_page:
                chap_page.write(page_actor)
            # print(json_content["acteur"]["uid"]["#text"])

    actors = sorted(actors, key=lambda d: d["acteur"]["etatCivil"]["ident"]["nom"])

    template = env.get_template(TEMPLATE_INDEX)
    page = template.render(actors=actors)
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)

    template = env.get_template(TEMPLATE_LIST)
    page = template.render(actors=actors)
    with open(OUTPUT_LIST, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)
        
    return actors