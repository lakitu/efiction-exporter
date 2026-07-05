# efiction-exporter

An AI-powered application to export online stories into an epub for offline reading


## How does it work?

.epub files follow a standard format, storing each chapter in html and zipping
the entire file structure into one file.

## File structure

META-INF/container.xml
EPUB/
-> css/style.css
-> font/
    -> FONT_FACE.otf
-> image/
    -> image.{jpg,gif,png,...} (note: imported as <img src="image/IMAGE_NAME.jpg" />)
-> chapter##.html
-> content.opf
    -> xml markup style 
mimetype
-> content is application/epub+zip

## Approach

strategy:
take url as input
determine things:
1. pull metadata
   - title
   - author
   - website
   - export_date
2. how to figure out next chapter (list or next)
3. where to pull chapter content
store findings as json

## Known Issues
- AO3 opens on 'are you sure' page -> this should work

## Run it on your own


