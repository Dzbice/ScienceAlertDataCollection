import requests
import time
import os

EMAIL = os.environ.get("SCIALERT_EMAIL","")

HEADERS = {"User-Agent": f"ScienceAlertDataCollection/0.1 (mailto:{EMAIL})"}

def download_pdf(url, path):
    time.sleep(1)
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.exceptions.Timeout:
        return {"ok": False, "reason": "timeout"}
    except requests.exceptions.RequestException as e:
        return {"ok": False, "reason": f"request error: {e}"}
    if response.status_code != 200:
        return {"ok": False, "reason": f"status {response.status_code}"}
    if b"%PDF" not in response.content[:1024]:
        content_type = response.headers.get("Content-Type", "?")
        return {"ok": False, "reason": f"not a PDF ({content_type})"}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    return {"ok": True, "reason": "saved"}


def get_pdf_urls(doi):
    try:
        response = requests.get(f"https://api.openalex.org/works/doi:{doi}", timeout=10)
    except requests.exceptions.RequestException:
        return []
    if response.status_code != 200:
        return []
    data = response.json()
    # best =free copy first, every other location as backups
    best = data.get("best_oa_location") or {}
    urls = [best.get("pdf_url")]
    for location in data.get("locations") or []:
        urls.append(location.get("pdf_url"))
    # drop Nones and duplicates
    return list(dict.fromkeys(url for url in urls if url))


# need to actuall make sure our doi is real
def doi_exist(doi):
    url = f"https://doi.org/api/handles/{doi}"
    try:
        response = requests.get(url, timeout=10)
        match response.status_code: 
            case 200: 
                return True
            case 404:
                return False
            case _: return None
    except requests.exceptions.RequestException:
        return None
    


def handler(doi, path):
    if doi == "":
        return {"ok": False, "reason": "no doi"}
    exists = doi_exist(doi)
    if exists is None:
        return {"ok": False, "reason": "request exception"}
    if exists is False:
        return {"ok": False, "reason": "doi doesn't exist"}

    urls = get_pdf_urls(doi)
    reasons = []
    if not urls:
        return {"ok": False, "reason": "no free copy found"}
    for url in urls:
        ok, why = download_pdf(url, path)
        if ok:
            return {"ok": True, "reason": "saved", "pdf_url": url}
        reasons.append(f"{url} -> {why}")
    return {"ok": False, "reason": " | ".join(reasons)}