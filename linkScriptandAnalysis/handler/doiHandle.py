import requests


HEADERS = {"User-Agent": "ScienceAlertDataCollection/0.1 (mailto:you@school.edu)"}

def download_pdf(url, path):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.exceptions.Timeout:
        return False, "timeout"
    except requests.exceptions.RequestException as e:
        return False, f"request error: {e}"
    if response.status_code != 200:
        return False, f"status {response.status_code}"
    if b"%PDF" not in response.content[:1024]:
        content_type = response.headers.get("Content-Type", "?")
        return False, f"not a PDF ({content_type})"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    return True, "saved"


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
    for url in urls:
        ok, why = download_pdf(url, path)
        if ok:
            return {"ok": True, "reason": "saved", "pdf_url": url}
        reasons.append(f"{url} -> {why}")
    return {"ok": False, "reason": " | ".join(reasons)}