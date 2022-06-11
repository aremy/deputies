import sys
from datetime import datetime
from itertools import groupby

from jinja2 import Environment, FileSystemLoader, pass_environment, select_autoescape
from jinja2.filters import _GroupTuple, make_attrgetter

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


@pass_environment
def do_sorted_groupby(environment, value, attribute):
    """ So that sort order is kept when using group by"""
    expr = make_attrgetter(environment, attribute)
    return [_GroupTuple(key, list(values)) for key, values in groupby(value, expr)]


def main() -> int:
    # Scrutins
    env = Environment(
        loader=FileSystemLoader("templates"), autoescape=select_autoescape()
    )
    env.filters["frenchdate"] = frenchdate
    env.filters["sorted_groupby"] = do_sorted_groupby

    import db

    reset = True
    con = db.init_db(reset)

    # TODO: separate the data frame/SQL builder from the generators
    # Uncomment to regenerate
    if reset:
        df_votes = scrutin.generate_scrutins(env)
        df_votes.to_sql("SCRUTINS", con, if_exists="append", index=False)

        fetched_organs = organs.get_organs()
        fetched_organs.to_sql("ORGANS", con, if_exists="append", index=False)
    
    # Actors
    actor.generate_actors(env, con, reset)
    actor.generate_actors_index(env, con)
    #actor.generate_actors_pages(env, con)
    exit()
    # df_actors = pd.DataFrame.from_dict(actors)
    # df_actors.to_sql("ACTORS", con, if_exists="replace")

    # Organes
    organs.generate_organs(env, fetched_organs, "CIRCONSCRIPTION", actor)
    organs.generate_organs(env, fetched_organs, "PARPOL", actor)
    organs.generate_organs(env, fetched_organs, "GE", actor)
    organs.generate_organs(env, fetched_organs, "GA", actor)
    organs.generate_organs(env, fetched_organs, "GP", actor)
    organs.generate_organs(env, fetched_organs, "MISINFO", actor)
    organs.generate_organs(env, fetched_organs, "ORGEXTPARL", actor)
    organs.generate_organs(env, fetched_organs, "MISINFOPRE", actor)
    organs.generate_organs(env, fetched_organs, "COMPER", actor)

    return 0


if __name__ == "__main__":
    sys.exit(main())
