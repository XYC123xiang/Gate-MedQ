import os
import json
import requests


ROOT = r"D:\论文\MML2026_Project\data\raw\vqa_rad"
os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    r = requests.get(url, timeout=120, headers=HEADERS, stream=True)
    r.raise_for_status()
    with open(path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)
    print("saved", path, os.path.getsize(path), flush=True)


# Dataset JSON / readme
json_url = "https://osf.io/download/6qdas/"
download(json_url, os.path.join(ROOT, "VQA_RAD Dataset Public.json"))
download("https://osf.io/download/bd96f/", os.path.join(ROOT, "Readme.docx"))

# Image folder, paginate through the OSF API
url = "https://api.osf.io/v2/nodes/89kps/files/osfstorage/5b21453986d8510011c277bc/"
n = 0
while url:
    r = requests.get(url, timeout=60, headers=HEADERS)
    r.raise_for_status()
    j = r.json()
    for it in j["data"]:
        a = it["attributes"]
        if a["kind"] != "file":
            continue
        name = a["name"]
        out = os.path.join(ROOT, "images", name)
        download(it["links"].get("download"), out)
        n += 1
    url = j.get("links", {}).get("next")
print("images", n, flush=True)
