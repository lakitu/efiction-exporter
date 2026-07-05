from pathlib import Path
import shutil
import tempfile
from extract_fields import pull_website
from set_metadata import set_metadata
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

TEST_URL = "https://archiveofourown.org/works/85521246/chapters/225934881?view_adult=true"

def __main__():
    tempDir = generate_epub_base()
    print("generated epub base")
    ch1, selectors, metadata = pull_website(TEST_URL)
    print("setting metadata in EPUB/content.opf")
    set_metadata(tempDir, metadata)
    build_chapters(TEST_URL, tempDir, selectors, metadata, ch1)

    tempDir.cleanup()

def generate_epub_base():
    tempDir = tempfile.TemporaryDirectory()
    path = Path(tempDir.name)

    (path / "META-INF").mkdir()
    (path / "EPUB").mkdir()
    shutil.copy2("./templates/mimetype", (path / "mimetype"))
    shutil.copy2("./templates/container.xml", (path / "META-INF/container.xml"))
    shutil.copy2("./templates/content.opf", (path / "EPUB/content.opf"))
    return tempDir 

def build_chapters(url:str, tempDir:tempfile.TemporaryDirectory[str], selectors, metadata, ch1):
    path = Path(tempDir.name)
    build_chapter(1, ch1, path, selectors)

    # with open(

def build_chapter(chapter_num:int, chapter_body:str, tempDirPath:Path, selectors):
    chapter_path = tempDirPath / f"EPUB/ch{chapter_num}.html"
    shutil.copy2("./templates/ch##.html", chapter_path)
    with open(chapter_path) as file:
        soup = BeautifulSoup(file, 'html.parser')

    chapter_content = 
    print(chapter_body)

    # soup.find('title').string = metadata["title"]
    # soup.find('section')['aria-label'] = metadata["title"]
    # soup.find('section').string = ch1


__main__()
