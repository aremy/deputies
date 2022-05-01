import sys

from jinja2 import Environment, FileSystemLoader, select_autoescape
from datetime import datetime
from lib import actor, organs, scrutin

"""
for filename in os.listdir(scrutins_folder):
    f = os.path.join(organ_folder, filename)
    if not os.path.isfile(f):
        continue
    with open(f) as jsonfile:
        json_content = json.load(jsonfile)
        print(json_content["scrutins"]["uid"])
"""

def frenchdate(input):
    return datetime.strptime(input, "%Y-%m-%d").strftime("%d/%m/%Y")

def main() -> int:
    # Scrutins
    env = Environment(
        loader=FileSystemLoader("templates"), autoescape=select_autoescape()
    )

    env.filters['frenchdate'] = frenchdate

    df_votes = scrutin.generate_scrutins(env)
    fetched_organs = organs.get_organs()
    
    # Actors
    actors = actor.generate_actors(env, df_votes, fetched_organs)

    # Organes
    organs.generate_organs(env, fetched_organs, "CIRCONSCRIPTION", actors)
    organs.generate_organs(env, fetched_organs, "PARPOL", actors)
    organs.generate_organs(env, fetched_organs, "GE", actors)
    organs.generate_organs(env, fetched_organs, "GA", actors)
    organs.generate_organs(env, fetched_organs, "GP", actors)
    organs.generate_organs(env, fetched_organs, "MISINFO", actors)
    organs.generate_organs(env, fetched_organs, "ORGEXTPARL", actors)
    organs.generate_organs(env, fetched_organs, "MISINFOPRE", actors)
    organs.generate_organs(env, fetched_organs, "COMPER", actors)

    return 0


if __name__ == "__main__":
    sys.exit(main())
