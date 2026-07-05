import urllib.request
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import json
from learn_website import learn_website

def pull_website(url:str):
    print("Requesting site " + url)
    headers = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36" }

    req = urllib.request.Request(url, None, headers)
    with urllib.request.urlopen(req) as res:
        print("Received request")
        soup = BeautifulSoup(res.read(), 'html.parser')

    print("Parsing output html with BeautifulSoup")
    for tag in soup.findAll(['script', 'style']):
        tag.decompose()
    selectors = get_selectors(url)
    if selectors == None:
        learn_website(url, soup)

    metadata = {}
    for data in selectors["metadata-selectors"]:
        selector = selectors["metadata-selectors"][data]
        metadata[data]=soup.select(selector)
        if metadata[data] != None and len(metadata[data]) > 0:
            metadata[data] = metadata[data][0].text.strip()
        else:
            metadata[data] = ""
    if metadata["publisher"] == "":
        metadata["publisher"] = urlsplit(url).hostname

    ch1 = soup.select('body')

    return (ch1, selectors, metadata)


def get_selectors(url:str):
    hostname = urlsplit(url).hostname
    with open("./website_formats.json") as formats:
        data = json.load(formats)

    return data[hostname]
