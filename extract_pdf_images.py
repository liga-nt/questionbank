#!/usr/bin/env python3
import fitz  # PyMuPDF
import os
from pathlib import Path

# Input PDF path
pdf_path = "/Users/npresnall/questionbank/Step_1_Sample_Items.pdf"

# Create output directory for images
output_dir = "/Users/npresnall/questionbank/extracted_images"
os.makedirs(output_dir, exist_ok=True)

# Open the PDF
pdf_document = fitz.open(pdf_path)

image_count = 0

print(f"Processing {len(pdf_document)} pages...")

# Iterate through each page
for page_num in range(len(pdf_document)):
    page = pdf_document[page_num]

    # Get all images on the page
    image_list = page.get_images(full=True)

    # Extract each image
    for img_index, img in enumerate(image_list):
        xref = img[0]

        # Extract the image
        base_image = pdf_document.extract_image(xref)
        image_bytes = base_image["image"]
        image_ext = base_image["ext"]

        # Save the image
        image_filename = f"page_{page_num + 1:03d}_img_{img_index + 1:02d}.{image_ext}"
        image_path = os.path.join(output_dir, image_filename)

        with open(image_path, "wb") as image_file:
            image_file.write(image_bytes)

        image_count += 1
        print(f"Extracted: {image_filename} (Page {page_num + 1})")

pdf_document.close()

print(f"\nTotal images extracted: {image_count}")
print(f"Images saved to: {output_dir}")
