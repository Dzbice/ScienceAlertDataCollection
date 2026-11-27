import requests
import json
from pathlib import Path

def failLogger(url, dir, imgNum, reason):
    with open("failedimgSave.txt","a") as log:
        log.write(f"{dir}/{imgNum}: {url} failed reason: {reason}\n")

def imgSaver(dir,imgNum,url):
    try:
        request = requests.get(url,timeout = 10)
        request.raise_for_status()
    except requests.exceptions.Timeout:
        print(f"TIMEOUT: {url}")
        failLogger(url, dir, imgNum, "timout")
        return                        # give up on this image, loop continues
    except requests.exceptions.RequestException as e:
        print(f"FAILED: {url} ({e})")
        failLogger(url, dir, imgNum, e)
        return
    img_data = request.content
    img_type = request.headers['Content-type'].split("/")[1]
    if imgNum == -1:
        path = Path(f"imgAndpaper/{dir}/teasingImg{dir}.{img_type}")
    else: 
        path = Path(f"imgAndpaper/{dir}/img{dir}{imgNum}.{img_type}")    
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(img_data)
#load json into dict
with open("ScienceAlertAnnotations.json","r") as annotationFile:
    annotations = json.load(annotationFile)
x = 0
for i in range(len(annotations)):
    annotationsResults =annotations[i]['annotations'][0]["result"]
    imgNumber = 0
    for j in annotationsResults:
        if 'value' not in j:
            continue
        if j["value"]["labels"][0] == "teasingImg":
            print("teasing: " + j["image_url"])
            imgSaver(i,-1,j["image_url"])
        elif j["value"]["labels"][0] == "img":
            print("normal: "+ j["image_url"])
            imgSaver(i,imgNumber,j["image_url"])
            imgNumber+=1
        else: continue
