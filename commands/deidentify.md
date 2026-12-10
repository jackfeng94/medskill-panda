---
description: Find and cover patient identifiers burned into images (scans, endoscopy captures, screenshots of the hospital system) in a folder, a deck or a Word file, and write clean copies.
---

# Cover patient identifiers in images

When the user runs `/medskill-panda:deidentify [file or folder]`:

1. **Find the input:** the file or folder given (images, `.pptx`, `.docx`), otherwise the
   project's `figures/` or the newest deck in `out/`.
2. **Load the `image-deidentify` skill** and run `scan`. If Tesseract is missing, say that
   every picture is "cannot verify" and that it can be installed from Studio's Setup page.
3. Show `scan.md` and the path of `review.html`; ask the user to look at the pictures marked
   `text to review` and to name any area OCR missed. Then `redact` into a new file or folder.
4. **Reply** with the counts, the clean file's path, and what still needs a person's eyes
   (faces, handwriting, `cannot verify`). Never call the result de-identified or safe.
