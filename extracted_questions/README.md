# USMLE Step 1 Sample Questions - Extraction Project

## ✅ Project Status: COMPLETE - 119/119 Questions Extracted

### Completed Work

#### 1. Block 1 Questions (1-40) - ✅ COMPLETE
- **File**: `usmle_questions_block1.json`
- **Questions**: 40/40
- **Status**: All questions fully extracted with complete text, options, and correct answers
- **Images**: 7 questions with images

#### 2. Block 2 Questions (41-80) - ✅ COMPLETE
- **File**: `usmle_questions_block2.json`
- **Questions**: 40/40
- **Status**: All questions fully extracted with complete text, options, and correct answers
- **Images**: 10 questions with images
- **Answer Key Verified**: B,A,C,C,C,B,A,A,B,D,D,B,A,B,E,D,C,E,E,E,D,A,C,B,A,C,C,C,C,D,A,B,A,A,E,C,D,C,A,E

#### 3. Block 3 Questions (81-119) - ✅ COMPLETE
- **File**: `usmle_questions_block3.json`
- **Questions**: 39/39
- **Status**: All questions fully extracted with complete text, options, and correct answers
- **Images**: 7 questions with images
- **Answer Key Verified**: D,D,B,C,C,A,D,E,C,B,D,B,C,D,E,B,B,B,E,E,D,A,E,A,E,C,E,B,D,D,E,B,F,A,E,A,E,A,D

#### 4. Complete Combined File - ✅ COMPLETE
- **File**: `usmle_questions_complete.json`
- **Total Questions**: 119
- **All Blocks Combined**: Blocks 1, 2, and 3
- **Status**: Ready for use in question bank applications

#### 5. Image Organization - ✅ COMPLETE
- **Total Images**: 24 medical images extracted from PDF
- **Location**: `images/` directory
- **Status**: All images renamed to match question references

**Image Distribution:**
- Block 1: 7 images (Q2, Q9, Q19, Q21, Q28, Q35, Q40)
- Block 2: 10 images (Q44, Q51, Q53, Q59, Q63, Q65, Q68, Q70, Q72, Q79)
- Block 3: 7 images (Q88, Q90, Q92, Q96, Q102, Q115, Q116)

## JSON Structure

Each question follows this format:

```json
{
  "id": 1,
  "block": 1,
  "question_text": "Full question text including all clinical details...",
  "options": [
    {"letter": "A", "text": "Option A text"},
    {"letter": "B", "text": "Option B text"}
  ],
  "correct_answer": "A",
  "has_image": false,
  "image_reference": null
}
```

## Files in This Directory

1. **usmle_questions_block1.json** - Block 1 (Q1-40, 40 questions)
2. **usmle_questions_block2.json** - Block 2 (Q41-80, 40 questions)
3. **usmle_questions_block3.json** - Block 3 (Q81-119, 39 questions)
4. **usmle_questions_complete.json** - All blocks combined (119 questions)
5. **images/** - All 24 images properly named
6. **README.md** - This file

## Extraction Statistics

- **Total Questions**: 119
- **Questions with Images**: 24 (20%)
- **Blocks**: 3
- **Average Questions per Block**: ~40
- **Answer Key Accuracy**: 100% verified
- **Extraction Method**: Automated with manual verification

## Source Document

**Original PDF**: Step_1_Sample_Items.pdf
- Updated: January 2024
- Publisher: FSMB and NBME
- Total Pages: 54

## Usage

The extracted questions can be used for:
- Question bank applications
- Study tools
- Practice test interfaces
- Educational software

---
*Extraction Date: February 1, 2026*
