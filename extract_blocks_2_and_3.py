#!/usr/bin/env python3
"""
Extract USMLE Step 1 Sample Questions - Block 2 (Q41-80) and Block 3 (Q81-119)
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

# PDF page ranges
BLOCK_2_PAGES = (21, 36)  # Pages 21-36 (inclusive)
BLOCK_3_PAGES = (37, 51)  # Pages 37-51 (inclusive)

def clean_text(text):
    """Clean extracted text"""
    if not text:
        return ""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove page numbers and headers
    text = re.sub(r'Page \d+ of \d+', '', text)
    return text.strip()

def extract_question_number(text):
    """Extract question number from text"""
    match = re.search(r'Item\s+(\d+)', text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None

def parse_options(text):
    """Extract options from question text"""
    options = []
    # Look for options A-F (or more)
    option_pattern = r'\(([A-Z])\)\s*([^\(]+?)(?=\([A-Z]\)|$)'
    matches = re.finditer(option_pattern, text)

    for match in matches:
        letter = match.group(1)
        option_text = clean_text(match.group(2))
        if option_text:
            options.append({
                "letter": letter,
                "text": option_text
            })

    return options

def extract_question_text(text):
    """Extract the main question text before options"""
    # Find where options start
    option_start = re.search(r'\(A\)', text)
    if option_start:
        question = text[:option_start.start()]
    else:
        question = text

    # Remove "Item X" header
    question = re.sub(r'Item\s+\d+.*?\n', '', question, flags=re.IGNORECASE)

    return clean_text(question)

def extract_block_questions(pdf_path, start_page, end_page, start_q, block_num, answers, images_set):
    """Extract questions from a block"""
    questions = []
    current_question_text = ""
    current_q_num = None

    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page - 1, end_page):  # pdfplumber uses 0-indexed pages
            if page_num >= len(pdf.pages):
                break

            page = pdf.pages[page_num]
            text = page.extract_text()

            if not text:
                continue

            # Check for new question
            q_num = extract_question_number(text)

            if q_num and start_q <= q_num < start_q + len(answers):
                # Save previous question if exists
                if current_question_text and current_q_num:
                    question_data = process_question(
                        current_q_num,
                        current_question_text,
                        block_num,
                        answers,
                        images_set,
                        start_q
                    )
                    if question_data:
                        questions.append(question_data)

                # Start new question
                current_q_num = q_num
                current_question_text = text
            else:
                # Continue accumulating text for current question
                if current_q_num:
                    current_question_text += "\n" + text

        # Process last question
        if current_question_text and current_q_num:
            question_data = process_question(
                current_q_num,
                current_question_text,
                block_num,
                answers,
                images_set,
                start_q
            )
            if question_data:
                questions.append(question_data)

    return questions

def process_question(q_num, text, block_num, answers, images_set, start_q):
    """Process a single question"""
    # Extract question text and options
    question_text = extract_question_text(text)
    options = parse_options(text)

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

def main():
    pdf_path = Path("/Users/npresnall/questionbank/Step_1_Sample_Items.pdf")
    output_dir = Path("/Users/npresnall/questionbank/extracted_questions")

    print("Extracting Block 2 (Questions 41-80)...")
    block2_questions = extract_block_questions(
        pdf_path,
        BLOCK_2_PAGES[0],
        BLOCK_2_PAGES[1],
        41,
        2,
        BLOCK_2_ANSWERS,
        BLOCK_2_IMAGES
    )

    print(f"Extracted {len(block2_questions)} questions from Block 2")

    print("\nExtracting Block 3 (Questions 81-119)...")
    block3_questions = extract_block_questions(
        pdf_path,
        BLOCK_3_PAGES[0],
        BLOCK_3_PAGES[1],
        81,
        3,
        BLOCK_3_ANSWERS,
        BLOCK_3_IMAGES
    )

    print(f"Extracted {len(block3_questions)} questions from Block 3")

    # Save Block 2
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

    output_file = output_dir / "usmle_questions_block2.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(block2_output, f, indent=2, ensure_ascii=False)
    print(f"\nSaved Block 2 to: {output_file}")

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

    output_file = output_dir / "usmle_questions_block3.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(block3_output, f, indent=2, ensure_ascii=False)
    print(f"Saved Block 3 to: {output_file}")

    # Create combined file
    print("\nCreating combined file...")
    combined_questions = block2_questions + block3_questions

    # Load Block 1
    block1_file = output_dir / "usmle_questions_block1.json"
    with open(block1_file, 'r', encoding='utf-8') as f:
        block1_data = json.load(f)

    all_questions = block1_data['questions'] + combined_questions

    complete_output = {
        "metadata": {
            "source": "USMLE Step 1 Sample Test Questions",
            "date": "January 2024",
            "total_questions": len(all_questions),
            "blocks": 3,
            "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)",
            "note": "Complete extraction of all 119 questions from Blocks 1, 2, and 3"
        },
        "questions": all_questions
    }

    complete_file = output_dir / "usmle_questions_complete.json"
    with open(complete_file, 'w', encoding='utf-8') as f:
        json.dump(complete_output, f, indent=2, ensure_ascii=False)
    print(f"Saved complete file to: {complete_file}")
    print(f"\nTotal questions extracted: {len(all_questions)}")

if __name__ == "__main__":
    main()
