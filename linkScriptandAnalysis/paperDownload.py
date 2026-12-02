from dotenv import load_dotenv
load_dotenv()
from handler import arxivHandle, doiHandle, natureHandle, genericHandle
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

#there's redirects in the list so deal with those
def cleanLink(link):
    if "redirectgat.com" in link:
        query = parse_qs(urlparse(link).query)
        if "url" in query:
            link = query["url"][0]
    return unquote(link)


def arxivCheck(link):
    found = re.search(r"arxiv\.org/(?:abs|pdf)/([^?#]+)",link)
    if found: 
        return found.group(1).removesuffix(".pdf") #get arxiv identifier part
    found = re.search(r"10\.48550/arxiv\.([^?#/]+)",link) #arxiv can be in doi link too
    if found:
        return found.group(1)
    return None
def natureCheck(link): 
    # three types of nature link
    #type 1 articles
    found = re.search(r"nature\.com/articles/(?:doi:10\.1038/)?([A-Za-z0-9.\-]+?)(?:\.e?pdf)?(?:[/?#]|$)", link)
    if found:
        return found.group(1)
    #type 2 journal location description
    found = re.search(r"nature\.com/.+/full/([A-Za-z0-9.\-]+?)\.html", link)
    if found:
        return found.group(1)
    #type 3, in doi
    doi = doiCheck(link)
    if doi and doi.startswith("10.1038/"):
        return doi.removeprefix("10.1038/")

def doiCheck(link):
    found = re.search(r"10\.\d{4,9}/[^\s?#&]+",link)
    if not found:
        return None
    doi = found.group(0)
    endings = ["/abstract", "/full", "/fulltext", "/meta", "/pdf", "/epdf",".pdf", ".epdf", ".full", ".html", "/"]
    stripped = True
    while stripped:
        stripped = False
        for end in endings: 
            if doi.endswith(end):
                doi = doi.removesuffix(end)
                stripped = True
    doi = re.sub(r"/figures?/\d+$","",doi)
    if doi.startswith("10.1101/"):
        doi=re.sub(r"v\d+$","",doi)
    return doi
    



def linkIdentify(link):
     if paper_id:= arxivCheck(link):
         return("arxiv", paper_id)
     elif paper_id:= natureCheck(link):
         return("nature", paper_id)
     elif paper_id:= doiCheck(link):
         return("doi", paper_id)
     else: 
         return("none", None)
     

def main():
    with open("linkScriptandAnalysis/links.json","r", encoding = "utf-8") as fp:
        links = json.load(fp)
    with open("linkScriptandAnalysis/log.txt","a") as log: 
        for index, link in links.items():
            path = Path(f"imgAndpaper/{index}/paper{index}.pdf")
            if path.exists():
                print(f"skip {index}, already exist")
                continue
            link = cleanLink(link)
            kind, paper_id = linkIdentify(link)
            match kind: 
                case "arxiv":
                    result = arxivHandle.handler(paper_id,path )
                case "nature":
                    result = natureHandle.handler(paper_id, path)
                case "doi":
                    result = doiHandle.handler(paper_id, path)
                case "none":
                    result = genericHandle.handler(link, path)
 
            status = "OK  " if result["ok"] else "FAIL"
            print(f"{status} {index} [{kind}] {link}")
            if not result["ok"]:
                print(f"      reason: {result['reason']}")
 
            # One line per attempt; flush so nothing is lost if you Ctrl+C
            entry = {"index": index, "link": link, "kind": kind, "id": paper_id, **result}
            log.write(json.dumps(entry) + "\n")
            log.flush()
if __name__ == "__main__":
    main()
                
                