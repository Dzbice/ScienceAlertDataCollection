import requests


def download_pdf(url, path):
    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.RequestException:
        return False
    if response.status_code != 200 or b"%PDF" not in response.content[:1024]:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    return True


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
    if not urls:
        return {"ok": False, "reason": "no free copy found"}
    for url in urls:
        if download_pdf(url, path):
            return {"ok": True, "reason": "saved", "pdf_url": url}
    return {"ok": False, "reason": f"all {len(urls)} copies failed to download"}