import json 
import tldextract
with open("linkScriptandAnalysis/links.json","r") as fp:
    links = json.load(fp)
domains = dict()
for url in links.values():
    ext = tldextract.extract(url)
    if f"{ext.domain}.{ext.suffix}" in domains:
        domains[f"{ext.domain}.{ext.suffix}" ]+=1
    else:
        domains[f"{ext.domain}.{ext.suffix}" ] = 1
with open("linkScriptandAnalysis/domainCount.json","w") as domainCount:
    json.dump(domains, domainCount,indent=4)