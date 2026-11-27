import json
with open("ScienceAlertAnnotations.json","r") as annotationFile:
    annotations = json.load(annotationFile)
links = dict()
for i in range(len(annotations)):
    annotationsResults =annotations[i]['annotations'][0]["result"]
    for j in annotationsResults:
        if 'value' not in j:
            continue
        if j["value"]["labels"][0] == "url1":
            links[i] = j['paper_link'] 
        else: continue
with open("links.json","w") as fp:
    json.dump(links, fp, indent=4)