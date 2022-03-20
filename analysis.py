import sys

from jinja2 import Environment, FileSystemLoader, select_autoescape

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

def main() -> int:
    # Scrutins
    env = Environment(
        loader=FileSystemLoader("templates"), autoescape=select_autoescape()
    )
    df_votes = scrutin.generate_scrutins(env)

    fetched_organs = organs.get_organs()
    # Circonscriptions
    organs.generate_organs(env, fetched_organs, "CIRCONSCRIPTION")
    organs.generate_organs(env, fetched_organs, "PARPOL")

    # Actors
    actor.generate_actors(env, df_votes, [
        organ
        for organ in fetched_organs
        if organ["organe"]["codeType"] == "PARPOL"])

    return 0


if __name__ == "__main__":
    sys.exit(main())
