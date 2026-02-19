#!/usr/bin/env python3
"""
Extract USMLE Step 1 Sample Questions - Block 2 (Q41-80) and Block 3 (Q81-119)
Improved version with better parsing
"""

import pdfplumber
import json
import re
from pathlib import Path

# Answer keys
BLOCK_2_ANSWERS = "B,A,C,C,C,B,A,A,B,D,D,B,A,B,E,D,C,E,E,E,D,A,C,B,A,C,C,C,C,D,A,B,A,A,E,C,D,C,A,E".split(',')
BLOCK_3_ANSWERS = "D,D,B,C,C,A,D,E,C,B,D,B,C,D,E,B,B,B,E,E,D,A,E,A,E,C,E,B,D,D,E,B,F,A,E,A,E,A,D".split(',')

# Questions with images
BLOCK_2_IMAGES = {44, 51, 53, 59, 63, 65, 68, 70, 72, 79}
BLOCK_3_IMAGES = {88, 90, 92, 96, 102, 115, 116}

def extract_all_text_from_pages(pdf_path, start_page, end_page):
    """Extract all text from a page range"""
    all_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page - 1, end_page):
            if page_num >= len(pdf.pages):
                break
            page = pdf.pages[page_num]
            text = page.extract_text()
            if text:
                all_text += text + "\n"
    return all_text

def split_into_questions(text, start_q, end_q):
    """Split text into individual questions"""
    questions = {}

    # Pattern to match question numbers (e.g., "41. ", "42. ")
    # The question starts with number and period, ends before the next number
    for q_num in range(start_q, end_q + 1):
        # Match from "X. " to the start of "(X+1). " or end of text
        if q_num < end_q:
            pattern = rf'{q_num}\.\s+(.*?)(?=\n{q_num + 1}\.\s+|\Z)'
        else:
            pattern = rf'{q_num}\.\s+(.*?)(?=\Z)'

        match = re.search(pattern, text, re.DOTALL)
        if match:
            questions[q_num] = match.group(1).strip()

    return questions

def parse_single_question(q_text):
    """Parse a single question into text and options"""
    # Find where options start (look for "(A)")
    option_match = re.search(r'\(A\)', q_text)

    if not option_match:
        return None, []

    question_text = q_text[:option_match.start()].strip()
    options_text = q_text[option_match.start():].strip()

    # Extract options
    options = []
    # Match (A) text... (B) text... etc.
    option_pattern = r'\(([A-Z])\)\s*([^\(]*?)(?=\([A-Z]\)|\Z)'
    matches = re.finditer(option_pattern, options_text, re.DOTALL)

    for match in matches:
        letter = match.group(1)
        text = match.group(2).strip()
        # Clean up the text
        text = re.sub(r'\s+', ' ', text)
        if text:
            options.append({
                "letter": letter,
                "text": text
            })

    # Clean up question text
    question_text = re.sub(r'\s+', ' ', question_text)

    return question_text, options

def create_question_json(q_num, q_text, block_num, answers, images_set, start_q):
    """Create JSON structure for a question"""
    question_text, options = parse_single_question(q_text)

    if not question_text or not options:
        return None

    # Get correct answer
    answer_index = q_num - start_q
    if answer_index < 0 or answer_index >= len(answers):
        correct_answer = None
    else:
        correct_answer = answers[answer_index]

    # Check for images
    has_image = q_num in images_set
    image_ref = f"question_{q_num}_image.png" if has_image else None

    return {
        "id": q_num,
        "block": block_num,
        "question_text": question_text,
        "options": options,
        "correct_answer": correct_answer,
        "has_image": has_image,
        "image_reference": image_ref
    }

def extract_block(pdf_path, start_page, end_page, start_q, end_q, block_num, answers, images_set):
    """Extract all questions from a block"""
    print(f"Extracting text from pages {start_page}-{end_page}...")
    text = extract_all_text_from_pages(pdf_path, start_page, end_page)

    print(f"Splitting into individual questions ({start_q}-{end_q})...")
    raw_questions = split_into_questions(text, start_q, end_q)

    print(f"Found {len(raw_questions)} questions")

    questions = []
    for q_num in range(start_q, end_q + 1):
        if q_num in raw_questions:
            question_json = create_question_json(
                q_num,
                raw_questions[q_num],
                block_num,
                answers,
                images_set,
                start_q
            )
            if question_json:
                questions.append(question_json)
                print(f"  ✓ Question {q_num}")
            else:
                print(f"  ✗ Failed to parse Question {q_num}")
        else:
            print(f"  ✗ Question {q_num} not found in text")

    return questions

def main():
    pdf_path = Path("/Users/npresnall/questionbank/Step_1_Sample_Items.pdf")
    output_dir = Path("/Users/npresnall/questionbank/extracted_questions")

    print("=" * 60)
    print("EXTRACTING BLOCK 2 (Questions 41-80)")
    print("=" * 60)
    block2_questions = extract_block(
        pdf_path,
        21,  # Start page
        36,  # End page
        41,  # First question
        80,  # Last question
        2,   # Block number
        BLOCK_2_ANSWERS,
        BLOCK_2_IMAGES
    )

    print(f"\n✓ Successfully extracted {len(block2_questions)}/40 questions from Block 2\n")

    print("=" * 60)
    print("EXTRACTING BLOCK 3 (Questions 81-119)")
    print("=" * 60)
    block3_questions = extract_block(
        pdf_path,
        37,  # Start page
        51,  # End page
        81,  # First question
        119, # Last question
        3,   # Block number
        BLOCK_3_ANSWERS,
        BLOCK_3_IMAGES
    )

    print(f"\n✓ Successfully extracted {len(block3_questions)}/39 questions from Block 3\n")

    # Save Block 2
    print("=" * 60)
    print("SAVING FILES")
    print("=" * 60)

    block2_output = {
        "metadata": {
            "source": "USMLE Step 1 Sample Test Questions",
            "date": "January 2024",
            "block": 2,
            "questions_range": "41-80",
            "total_questions": len(block2_questions),
            "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)"
        },
        "questions": block2_questions
    }

    block2_file = output_dir / "usmle_questions_block2.json"
    with open(block2_file, 'w', encoding='utf-8') as f:
        json.dump(block2_output, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved Block 2 to: {block2_file}")

    # Save Block 3
    block3_output = {
        "metadata": {
            "source": "USMLE Step 1 Sample Test Questions",
            "date": "January 2024",
            "block": 3,
            "questions_range": "81-119",
            "total_questions": len(block3_questions),
            "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)"
        },
        "questions": block3_questions
    }

    block3_file = output_dir / "usmle_questions_block3.json"
    with open(block3_file, 'w', encoding='utf-8') as f:
        json.dump(block3_output, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved Block 3 to: {block3_file}")

    # Create combined file
    print("\n" + "=" * 60)
    print("CREATING COMBINED FILE")
    print("=" * 60)

    # Load Block 1
    block1_file = output_dir / "usmle_questions_block1.json"
    with open(block1_file, 'r', encoding='utf-8') as f:
        block1_data = json.load(f)

    all_questions = block1_data['questions'] + block2_questions + block3_questions

    complete_output = {
        "metadata": {
            "source": "USMLE Step 1 Sample Test Questions",
            "date": "January 2024",
            "total_questions": len(all_questions),
            "blocks": 3,
            "block_1": "Questions 1-40",
            "block_2": "Questions 41-80",
            "block_3": "Questions 81-119",
            "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)",
            "extraction_date": "February 1, 2026",
            "note": "Complete extraction of all 119 questions from Blocks 1, 2, and 3"
        },
        "questions": all_questions
    }

    complete_file = output_dir / "usmle_questions_complete.json"
    with open(complete_file, 'w', encoding='utf-8') as f:
        json.dump(complete_output, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved complete file to: {complete_file}")

    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)
    print(f"Block 1: {len(block1_data['questions'])} questions")
    print(f"Block 2: {len(block2_questions)} questions")
    print(f"Block 3: {len(block3_questions)} questions")
    print(f"Total: {len(all_questions)} questions")
    print("=" * 60)

if __name__ == "__main__":
    main()
