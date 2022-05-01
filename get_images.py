import json
import os
import shutil

import requests

import time

try:
    from BeautifulSoup import BeautifulSoup
except ImportError:
    from bs4 import BeautifulSoup

start_time = time.time()


# <div class="deputes-image"> img src

# https://www.assemblee-nationale.fr/presse/photos.asp


# scrutins: https://data.assemblee-nationale.fr/static/openData/repository/15/loi/scrutins/Scrutins_XV.json.zip
#

ACTORS_FOLDER = os.path.join("_opendata", "acteur")
ORGANS_FOLDER = os.path.join("_opendata", "organe")
ACTORS_IMG_FOLDER = os.path.join("site", "static", "images", "avatars")
ACTORS_HATVP_FOLDER = os.path.join("site", "static", "xml", "hatvp")

def find_hatvp(url, actor_id, firstname, name):
    # a[class="button button--6 dl-declaration-history"]#href
    
    r = requests.get(url)
    html = r.text
    parsed_html = BeautifulSoup(html, features="html.parser")
    image_url = (
        parsed_html.body.findAll("a", attrs={"class": "button button--6 dl-declaration-history"})[1]
        #.find("href")
        .get("href")
    )
    #image_url = f"https://www2.assemblee-nationale.fr/{image_url}"
    
    response = requests.get(image_url)
    
    if response.status_code == 200:
        with open(os.path.join(ACTORS_HATVP_FOLDER, f"{actor_id}.xml"), "wb") as f:
            f.write(response.content)
            f.close()
    else:
        shutil.copyfile(
            "default.png",
            os.path.join(ACTORS_HATVP_FOLDER, f"{actor_id}.xml"),
        )

    with open(os.path.join(ACTORS_HATVP_FOLDER, f"{actor_id}.xml"), "wb") as f:
        f.write(response.content)
        f.close()
    
def find_avatar(actor_id):
    # Retrieve images
    url = f"https://www2.assemblee-nationale.fr/deputes/fiche/OMC_{actor_id}"
    r = requests.get(url)
    html = r.text
    parsed_html = BeautifulSoup(html, features="html.parser")
    image_url = (
        parsed_html.body.find("div", attrs={"class": "deputes-image"})
        .find("img")
        .get("src")
    )
    image_url = f"https://www2.assemblee-nationale.fr/{image_url}"

    response = requests.get(image_url)
    # todo: webp conversion at this moment?

    if response.status_code == 200:
        with open(os.path.join(ACTORS_IMG_FOLDER, f"{actor_id}.png"), "wb") as f:
            f.write(response.content)
            f.close()
    else:
        shutil.copyfile(
            "default.png",
            os.path.join(ACTORS_IMG_FOLDER, f"{actor_id}.png"),
        )

    with open(os.path.join(ACTORS_IMG_FOLDER, f"{actor_id}.png"), "wb") as f:
        f.write(response.content)
        f.close()


if __name__ == "__main__":
    ACTORS_DIR = os.path.join("_opendata", "acteur")
    ORGANS_DIR = os.path.join("_opendata", "organe")

    for (dirpath, dirnames, filenames) in os.walk(ACTORS_DIR):
        for filename in filenames:
            with open(os.path.join(dirpath, filename)) as f:
                actor = json.load(f)
                print(actor["acteur"]["uid"]["#text"])
                find_avatar(actor["acteur"]["uid"]["#text"])
                try:
                    find_hatvp(
                        actor["acteur"]["uri_hatvp"],
                        actor["acteur"]["uid"]["#text"],
                        actor["acteur"]["etatCivil"]["ident"]["prenom"],
                        actor["acteur"]["etatCivil"]["ident"]["nom"],
                    )
                except Exception as e:
                    continue

    print("--- %s seconds ---" % (time.time() - start_time))
