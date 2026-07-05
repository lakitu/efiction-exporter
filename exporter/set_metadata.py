import xml.etree.ElementTree as ET
from pathlib import Path 
from tempfile import TemporaryDirectory

def set_metadata(tempDir:TemporaryDirectory[str], metadata):
    content_opf_path = Path(tempDir.name) / "EPUB/content.opf"
    tree = ET.parse(content_opf_path)
    xmlns = "{http://www.idpf.org/2007/opf}"
    xmlns_dc = "{http://purl.org/dc/elements/1.1/}"
    metadata_elem = tree.find(f'{xmlns}metadata')
    if metadata_elem == None:
        print("failed to update metadata")
        return

    title_elem = metadata_elem.find(f"{xmlns_dc}title")
    publisher_elem = metadata_elem.find(f'{xmlns_dc}publisher')
    creator_elem = metadata_elem.find(f'{xmlns_dc}creator')
    date_elem = metadata_elem.find(f'{xmlns_dc}date')

    title_elem.text = metadata["title"]
    publisher_elem.text = metadata["publisher"]
    creator_elem.text = metadata["author"]
    date_elem.text = metadata["date"]

    tree.write(content_opf_path)
