# PDF Craft CLI

Run tools without the GUI:

```bash
python main.py cli --help
```

## Examples

```bash
# Split into pages
python main.py cli split -i document.pdf -o ./pages/

# Merge files
python main.py cli merge a.pdf b.pdf -o merged.pdf

# Extract pages 1 and 3
python main.py cli extract -i doc.pdf -o part.pdf -p 1,3

# Rotate
python main.py cli rotate -i doc.pdf -o rot.pdf -d right

# Compress
python main.py cli compress -i doc.pdf -o small.pdf --preset medium

# Encrypt / decrypt
python main.py cli encrypt -i doc.pdf -o locked.pdf --password secret
python main.py cli decrypt -i locked.pdf -o open.pdf --password secret

# OCR (needs Tesseract + Poppler + pytesseract)
python main.py cli ocr -i scan.pdf -o searchable.pdf --lang eng

# Convert
python main.py cli pdf2images -i doc.pdf -o ./images/
python main.py cli images2pdf page1.png page2.png -o out.pdf
python main.py cli pdf2word -i doc.pdf -o doc.docx
```

Exit code is `0` on success, `1` on error.
