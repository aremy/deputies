import json
import logging
import os
from typing import List

import pandas as pd
from jinja2 import Environment

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


SCRUTINS_FOLDER = os.path.join("_opendata", "scrutins")


def enrich_votes(votes: List[str], voters: list, type: str, original_object):
    for voter in voters:
        votes.append(
            {
                "uid": original_object["scrutin"]["uid"],
                "date": original_object["scrutin"]["dateScrutin"],
                "type": type,
                "acteurRef": voter["acteurRef"],
                "mandatRef": voter["mandatRef"],
                "causePositionVote": voter.get("causePositionVote", ""),
            }
        )


def generate_scrutins(env: Environment):
    scrutins = []
    # ============== Scrutins
    logger.info("Parsing Votes")
    votes = []
    for filename in os.listdir(SCRUTINS_FOLDER):
        f = os.path.join(SCRUTINS_FOLDER, filename)
        if not os.path.isfile(f):
            continue
        with open(f) as jsonfile:
            json_content = json.load(jsonfile)
            scrutins.append(json_content)
            # print(json_content["scrutins"]["uid"]

            for group in json_content["scrutin"]["ventilationVotes"]["organe"][
                "groupes"
            ]["groupe"]:
                # Check if array
                if group["vote"]["decompteNominatif"]["pours"]:
                    voters = group["vote"]["decompteNominatif"]["pours"]["votant"]
                    if not isinstance(voters, list):
                        voters = [voters]
                    enrich_votes(votes, voters, "POUR", json_content)

                if group["vote"]["decompteNominatif"]["contres"]:
                    voters = group["vote"]["decompteNominatif"]["contres"]["votant"]
                    if not isinstance(voters, list):
                        voters = [voters]
                    enrich_votes(votes, voters, "CONTRE", json_content)

                if group["vote"]["decompteNominatif"]["nonVotants"]:
                    voters = group["vote"]["decompteNominatif"]["nonVotants"]["votant"]
                    if not isinstance(voters, list):
                        voters = [voters]
                    enrich_votes(votes, voters, "NON_VOTANT", json_content)

                """if group["vote"]["decompteNominatif"]["nonVotantsVolontaires"]:
                    voters = group["vote"]["decompteNominatif"]["nonVotantsVolontaires"]["votant"]
                    if not isinstance(voters, list):
                        voters = [voters]
                    enrich_votes(votes, voters, "NON_VOTANT_VOLONTAIRE", json_content)
                """
                if group["vote"]["decompteNominatif"]["abstentions"]:
                    voters = group["vote"]["decompteNominatif"]["abstentions"]["votant"]
                    if not isinstance(voters, list):
                        voters = [voters]
                    enrich_votes(votes, voters, "ABSTENTION", json_content)

    # print(votes) # Load me in Pandas
    df_votes = pd.DataFrame.from_dict(votes)
    pd.to_datetime(df_votes["date"])

    return df_votes
