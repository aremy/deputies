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
    result = df_votes[
        (df_votes["acteurRef"] == actor_id)]
    if filter_type:
        result = result[result["type"] == filter_type]
    return result
    #return df_votes[
    #    (df_votes["acteurRef"] == actor_id) & (df_votes["type"] == filter_type)
    #]
def get_votes_missed(
    df_votes: pd.DataFrame, actor_id: str
) -> dict:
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
    #test = pd.DataFrame([{"a":"test", "b":1},{"a":"test", "b":2},{"a":"test2", "b": 25}, {"a":"test2", "b":4}])
    #groups = test.groupby(by=["a"])
    #groups.filter(lambda g: (g['b'] != 25).all())["a"].unique()

    return result

def get_heatmap_votes(df_votes: pd.DataFrame, actor_id: str, filter_type: str = None
) -> dict:
    entries = (get_votes_foragainst(df_votes, actor_id, filter_type)
        .groupby("date")
        .size()
        .reset_index(name="count")
        )
    
    entries['date'] = pd.to_datetime(entries['date'] )
    entries['date'] = (entries['date'] - pd.Timestamp("1970-01-01")) // pd.Timedelta('1s')
    #entries = entries.set_index("date").to_dict("records")
    
    result = pd.DataFrame([entries["count"].tolist()], columns=entries["date"], index=None).to_dict(orient="records")
    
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
                get_votes_foragainst(
                    df_votes, json_content["acteur"]["uid"]["#text"], "POUR"
                ).index
            )
            json_content["contres"] = len(
                get_votes_foragainst(
                    df_votes, json_content["acteur"]["uid"]["#text"], "CONTRE"
                ).index
            )
            json_content["abstentions"] = len(
                get_votes_foragainst(
                    df_votes, json_content["acteur"]["uid"]["#text"], "ABSTENTION"
                ).index
            )
            json_content["nonVotants"] = len(
                get_votes_foragainst(
                    df_votes, json_content["acteur"]["uid"]["#text"], "NON_VOTANT"
                ).index
            )
            """
            json_content["missed"] = len(
                get_votes_missed(
                    df_votes, json_content["acteur"]["uid"]["#text"]
                ).index
            )
            """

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
                if "election" in mandat.keys():
                    mandat["election"]["circonscription"] = [
                        organ
                        for organ in organs
                        if organ["organe"]["uid"]
                        == mandat["election"].get("refCirconscription")
                    ]
                if len(mandat["organ"]) == 0:
                    print(mandat["organes"]["organeRef"])
                else:
                    mandat["organ"] = mandat["organ"][0]

            actors.append(json_content)

            page_actor = template_actor.render(
                actor=json_content,
                allvotes=get_heatmap_votes(df_votes, json_content["acteur"]["uid"]["#text"]),
                votes=[
                    {
                        "label": "Pour",
                        "data": get_grouped_votes_foragainst(
                            df_votes, json_content["acteur"]["uid"]["#text"], "POUR"
                        ),
                        "borderColor": "#43a047",
                        "backgroundColor": "#43a047",
                        "borderWidth": 1,
                        "fill": "false",
                    },
                    {
                        "label": "Contre",
                        "data": get_grouped_votes_foragainst(
                            df_votes, json_content["acteur"]["uid"]["#text"], "CONTRE"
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
                            json_content["acteur"]["uid"]["#text"],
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
                            json_content["acteur"]["uid"]["#text"],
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
                f"{OUTPUT_DETAIL}/{json_content['acteur']['uid']['#text']}.html",
                "w",
                encoding="utf-8",
            ) as chap_page:
                chap_page.write(page_actor)
            # print(json_content["acteur"]["uid"]["#text"])

    # actors = sorted(actors, key=lambda d: d["acteur"]["etatCivil"]["ident"]["nom"])

    template = env.get_template(TEMPLATE_INDEX)
    page = template.render(actors=actors)
    with open(OUTPUT_INDEX, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)

    template = env.get_template(TEMPLATE_LIST)
    page = template.render(actors=actors)
    with open(OUTPUT_LIST, "w", encoding="utf-8") as chap_page:
        chap_page.write(page)

    return actors
