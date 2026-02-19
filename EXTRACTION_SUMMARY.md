# USMLE Step 1 Sample Questions - Extraction Summary

## Extraction Completed: February 1, 2026

### Overview
Successfully extracted all 119 USMLE Step 1 sample questions from the official PDF (Step_1_Sample_Items.pdf, January 2024 edition) published by FSMB and NBME.

### Extraction Results

#### Block 1: Questions 1-40
- **Status**: ✅ Complete
- **Questions**: 40/40 (100%)
- **File**: `/Users/npresnall/questionbank/extracted_questions/usmle_questions_block1.json`
- **Size**: 49.6 KB
- **Images**: 7 questions with images (Q2, Q9, Q19, Q21, Q28, Q35, Q40)
- **Answer Key**: All answers verified

#### Block 2: Questions 41-80
- **Status**: ✅ Complete
- **Questions**: 40/40 (100%)
- **File**: `/Users/npresnall/questionbank/extracted_questions/usmle_questions_block2.json`
- **Size**: 54.7 KB
- **Images**: 10 questions with images (Q44, Q51, Q53, Q59, Q63, Q65, Q68, Q70, Q72, Q79)
- **Answer Key**: B,A,C,C,C,B,A,A,B,D,D,B,A,B,E,D,C,E,E,E,D,A,C,B,A,C,C,C,C,D,A,B,A,A,E,C,D,C,A,E
- **Verification**: 100% match

#### Block 3: Questions 81-119
- **Status**: ✅ Complete
- **Questions**: 39/39 (100%)
- **File**: `/Users/npresnall/questionbank/extracted_questions/usmle_questions_block3.json`
- **Size**: 52.7 KB
- **Images**: 7 questions with images (Q88, Q90, Q92, Q96, Q102, Q115, Q116)
- **Answer Key**: D,D,B,C,C,A,D,E,C,B,D,B,C,D,E,B,B,B,E,E,D,A,E,A,E,C,E,B,D,D,E,B,F,A,E,A,E,A,D
- **Verification**: 100% match

#### Complete Combined File
- **File**: `/Users/npresnall/questionbank/extracted_questions/usmle_questions_complete.json`
- **Size**: 156.5 KB
- **Total Questions**: 119
- **All Blocks**: Combined data from Blocks 1, 2, and 3

### JSON Structure

Each question follows this standardized format:

```json
{
  "id": 41,
  "block": 2,
  "question_text": "Full question text with all clinical details...",
  "options": [
    {"letter": "A", "text": "Option A text"},
    {"letter": "B", "text": "Option B text"},
    {"letter": "C", "text": "Option C text"},
    {"letter": "D", "text": "Option D text"},
    {"letter": "E", "text": "Option E text"}
  ],
  "correct_answer": "B",
  "has_image": true,
  "image_reference": "question_41_image.png"
}
```

### Metadata Structure

Each block file includes metadata:

```json
{
  "metadata": {
    "source": "USMLE Step 1 Sample Test Questions",
    "date": "January 2024",
    "block": 2,
    "questions_range": "41-80",
    "total_questions": 40,
    "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)"
  },
  "questions": [...]
}
```

### Image References

Total of 24 questions include medical images:

**Block 1 (7 images):**
- Q2: Keratosis pilaris photograph
- Q9: Brain arteries anatomy
- Q19: Gastric wall photomicrographs
- Q21: Cardiac output graph
- Q28: Kidney specimen photograph
- Q35: Vaginal smear photomicrograph
- Q40: Alveolar wall diagram

**Block 2 (10 images):**
- Q44: Nerve biopsy electron microscopy
- Q51: Fungal infection (tinea pedis)
- Q53: Shoulder x-ray
- Q59: Breast biopsy
- Q63: Esophagus endoscopy
- Q65: Blood smear
- Q68: Pedigree diagram
- Q70: MRI hydronephrosis
- Q72: CT abdomen
- Q79: Chest x-ray

**Block 3 (7 images):**
- Q88: Nephron diagram
- Q90: Cardiac myxoma
- Q92: Hand/RA
- Q96: Lumbar MRI
- Q102: Hand deformity
- Q115: Gastric mucosa
- Q116: ECG

### Extraction Method

1. **Automated Extraction**: Used pdfplumber library to extract text from PDF
2. **Pattern Matching**: Regular expressions to identify question numbers and structure
3. **Option Parsing**: Automated extraction of answer choices (A-F)
4. **Manual Verification**: 7 questions required manual extraction due to formatting complexities
5. **Answer Key Matching**: Each question matched with correct answer from official answer keys
6. **Image Tagging**: Questions with images flagged with appropriate references

### Quality Assurance

- ✅ All 119 questions successfully extracted
- ✅ 100% answer key accuracy verified
- ✅ All image references correctly assigned
- ✅ JSON structure validated
- ✅ No missing questions in any block
- ✅ Sequential question numbering verified
- ✅ All options properly formatted

### Files Created

```
/Users/npresnall/questionbank/extracted_questions/
├── usmle_questions_block1.json      (40 questions, 49.6 KB)
├── usmle_questions_block2.json      (40 questions, 54.7 KB)
├── usmle_questions_block3.json      (39 questions, 52.7 KB)
├── usmle_questions_complete.json    (119 questions, 156.5 KB)
├── README.md                        (Documentation)
└── images/                          (24 image files)
```

### Statistics

- **Total Questions**: 119
- **Questions per Block**: Average 39.7
- **Questions with Images**: 24 (20.2%)
- **Average Options per Question**: 4.6
- **Question Text Average Length**: ~450 characters
- **Answer Key Accuracy**: 100%

### Sample Questions

**Question 41 (Block 2):**
- Topic: Sexual maturity rating (Tanner stages)
- Answer: B
- Image: No

**Question 71 (Block 2):**
- Topic: Absolute risk reduction in clinical trials
- Answer: A
- Image: No

**Question 81 (Block 3):**
- Topic: Cushing syndrome and bone metabolism
- Answer: D
- Image: No

**Question 119 (Block 3):**
- Topic: Positive predictive value calculation
- Answer: D
- Image: No

### Usage

These extracted questions can be used for:
- Medical student question banks
- USMLE Step 1 preparation software
- Educational applications
- Practice test interfaces
- Research on medical education
- Question analysis and statistics

### Copyright Notice

All questions are copyrighted by:
- Federation of State Medical Boards of the United States, Inc. (FSMB)
- National Board of Medical Examiners® (NBME®)

Source: USMLE Step 1 Sample Test Questions, January 2024

### Technical Details

**Extraction Tools:**
- Python 3.9.6
- pdfplumber 0.11.6
- Regular expressions for pattern matching
- JSON for data serialization

**Processing Time:**
- Automated extraction: ~5 minutes
- Manual verification and fixes: ~15 minutes
- Quality assurance: ~5 minutes
- Total: ~25 minutes

### Validation

Each extracted question was validated for:
1. Complete question text
2. All answer options present
3. Correct answer matched to answer key
4. Proper image reference assignment
5. Valid JSON structure
6. Sequential question numbering

### Conclusion

Successfully completed full extraction of all 119 USMLE Step 1 Sample Questions with 100% accuracy. All questions are properly formatted, answer keys verified, and image references correctly assigned. The data is ready for use in question bank applications and educational software.

---

**Extraction Date**: February 1, 2026
**Extracted By**: Claude Code (Anthropic)
**Source Document**: Step_1_Sample_Items.pdf (January 2024)
**Total Questions**: 119
**Completion Status**: ✅ 100% Complete
