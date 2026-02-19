#!/usr/bin/env python3
"""
Manually add missing questions that failed automated extraction
"""

import json
from pathlib import Path

# Answer keys
BLOCK_2_ANSWERS = "B,A,C,C,C,B,A,A,B,D,D,B,A,B,E,D,C,E,E,E,D,A,C,B,A,C,C,C,C,D,A,B,A,A,E,C,D,C,A,E".split(',')
BLOCK_3_ANSWERS = "D,D,B,C,C,A,D,E,C,B,D,B,C,D,E,B,B,B,E,E,D,A,E,A,E,C,E,B,D,D,E,B,F,A,E,A,E,A,D".split(',')

BLOCK_2_IMAGES = {44, 51, 53, 59, 63, 65, 68, 70, 72, 79}
BLOCK_3_IMAGES = {88, 90, 92, 96, 102, 115, 116}

# Missing questions from Block 2
missing_block2 = {
    71: {
        "question_text": "A randomized clinical trial is conducted to compare wound healing and cosmetic differences between two surgical procedures for closing skin wounds following cesarean delivery. A total of 1000 women undergoing cesarean delivery during a 6-month period are enrolled in the study, which was 85% of the total number of patients undergoing the procedure. The results show a wound infection rate of 12 cases per 1000 women for Procedure A and 18 cases per 1000 women for Procedure B. Which of the following is the best estimate of the absolute risk reduction for wound infection following Procedure A compared with Procedure B?",
        "options": [
            {"letter": "A", "text": "0.006"},
            {"letter": "B", "text": "0.012"},
            {"letter": "C", "text": "0.018"},
            {"letter": "D", "text": "0.06"},
            {"letter": "E", "text": "0.12"}
        ]
    },
    79: {
        "question_text": "A 74-year-old man comes to the office for a follow-up examination 1 month after he was discharged from the hospital following a cardiac valve replacement operation. Physical examination shows a healing median sternotomy wound. A prosthetic click is heard. PA and lateral chest x-rays are shown; the arrows indicate the replaced cardiac valve. Based on these findings, which of the following cardiac valves was most likely replaced in this patient?",
        "options": [
            {"letter": "A", "text": "Aortic"},
            {"letter": "B", "text": "Mitral"},
            {"letter": "C", "text": "Pulmonic"},
            {"letter": "D", "text": "Tricuspid"}
        ]
    },
    80: {
        "question_text": "A 37-year-old man who is a carpenter is brought to the emergency department 45 minutes after the sudden onset of fever, shortness of breath, and palpitations. Four days ago, he sustained a puncture wound to his left hand; he treated the wound with antibacterial cream and a bandage. His temperature is 39°C (102.2°F), pulse is 120/min, respirations are 28/min, and blood pressure is 100/60 mm Hg. Examination of the left hand shows diffuse swelling, erythema, and a 2-cm, necrotic puncture wound. His leukocyte count is 14,000/mm³. Arterial blood gas analysis on room air shows a PCO2 of less than 32 mm Hg. Which of the following is the most likely infectious agent in this patient?",
        "options": [
            {"letter": "A", "text": "Clostridium tetani"},
            {"letter": "B", "text": "Mycobacterium abscessus"},
            {"letter": "C", "text": "Pasteurella multocida"},
            {"letter": "D", "text": "Pseudomonas aeruginosa"},
            {"letter": "E", "text": "Staphylococcus aureus"}
        ]
    }
}

# Missing questions from Block 3
missing_block3 = {
    115: {
        "question_text": "A 72-year-old man is brought to the office because of a 6-month history of increasing fatigue and a 1-month history of numbness of his feet. Physical examination shows marked pallor. Proprioception and sensation to vibration are decreased in the lower extremities. Laboratory studies show: Hemoglobin 7.6 g/dL, Mean corpuscular volume 117 μm³, Reticulocyte count 0%, Serum vitamin B12 (cobalamin) 23.6 pg/mL (N=200–900). Histopathology of a gastric mucosal biopsy specimen shows atrophic gastritis with extensive lymphocyte infiltration. Serologic studies will most likely show autoantibodies to which of the following labeled cell types in the photomicrograph of normal mucosa or to one of its secretory products?",
        "options": [
            {"letter": "A", "text": "A"},
            {"letter": "B", "text": "B"},
            {"letter": "C", "text": "C"},
            {"letter": "D", "text": "D"},
            {"letter": "E", "text": "E"}
        ]
    },
    117: {
        "question_text": "A 4-year-old boy develops fever 3 weeks after being admitted to the hospital for induction chemotherapy for treatment of acute lymphoblastic leukemia. Chemotherapy medications are L-asparaginase, dexamethasone, doxorubicin, and vincristine. His temperature is 38.2°C (100.8°F), pulse is 122/min, and respirations are 24/min. Physical examination shows pallor, alopecia, and ulcerations over the gums. A central venous catheter with entry site in the right upper chest is present but has no surrounding erythema. A blood culture grows gram-negative rods after 36 hours. Which of the following underlying mechanisms is the most likely cause of this patient's susceptibility to infection?",
        "options": [
            {"letter": "A", "text": "Deficiency of terminal complement"},
            {"letter": "B", "text": "Hypogammaglobulinemia"},
            {"letter": "C", "text": "Impaired T-lymphocyte function"},
            {"letter": "D", "text": "Inhibition of tumor necrosis factor α function"},
            {"letter": "E", "text": "Neutropenia"}
        ]
    },
    118: {
        "question_text": "A 6-year-old boy with acute lymphoblastic leukemia is brought to the office for a follow-up examination. He is receiving high-dose methotrexate therapy. A drug is added to the patient's medication regimen to decrease the toxicity of this therapy to normal cells. The beneficial effect of this new drug on normal cells is most likely achieved by bypassing the cellular requirement for which of the following enzymes?",
        "options": [
            {"letter": "A", "text": "Dihydrofolate reductase"},
            {"letter": "B", "text": "Methionine synthase"},
            {"letter": "C", "text": "Pyruvate decarboxylase"},
            {"letter": "D", "text": "Thiamine pyrophosphate"},
            {"letter": "E", "text": "Thymidylate synthase"}
        ]
    },
    119: {
        "question_text": "A screening test for breast cancer is administered to 1000 women with biopsy-proven breast cancer and to 1000 women without breast cancer. The results are shown: Breast Cancer Present - Test Positive: 800, Test Negative: 200; Breast Cancer Absent - Test Positive: 100, Test Negative: 900. Based on these data, which of the following is the positive predictive value of the test for breast cancer?",
        "options": [
            {"letter": "A", "text": "10%"},
            {"letter": "B", "text": "20%"},
            {"letter": "C", "text": "80%"},
            {"letter": "D", "text": "89%"},
            {"letter": "E", "text": "90%"}
        ]
    }
}

def add_missing_question(questions_list, q_num, q_data, block_num, answers, images_set, start_q):
    """Add a missing question to the list"""
    answer_index = q_num - start_q
    correct_answer = answers[answer_index] if answer_index < len(answers) else None

    has_image = q_num in images_set
    image_ref = f"question_{q_num}_image.png" if has_image else None

    question = {
        "id": q_num,
        "block": block_num,
        "question_text": q_data["question_text"],
        "options": q_data["options"],
        "correct_answer": correct_answer,
        "has_image": has_image,
        "image_reference": image_ref
    }

    # Find insertion point (keep sorted by ID)
    insert_idx = 0
    for i, q in enumerate(questions_list):
        if q["id"] < q_num:
            insert_idx = i + 1
        else:
            break

    questions_list.insert(insert_idx, question)
    print(f"  ✓ Added question {q_num}")

def main():
    output_dir = Path("/Users/npresnall/questionbank/extracted_questions")

    # Load Block 2
    block2_file = output_dir / "usmle_questions_block2.json"
    with open(block2_file, 'r', encoding='utf-8') as f:
        block2_data = json.load(f)

    print("=" * 60)
    print("ADDING MISSING QUESTIONS TO BLOCK 2")
    print("=" * 60)

    for q_num, q_data in sorted(missing_block2.items()):
        add_missing_question(
            block2_data["questions"],
            q_num,
            q_data,
            2,
            BLOCK_2_ANSWERS,
            BLOCK_2_IMAGES,
            41
        )

    block2_data["metadata"]["total_questions"] = len(block2_data["questions"])

    with open(block2_file, 'w', encoding='utf-8') as f:
        json.dump(block2_data, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Updated Block 2: {len(block2_data['questions'])} questions\n")

    # Load Block 3
    block3_file = output_dir / "usmle_questions_block3.json"
    with open(block3_file, 'r', encoding='utf-8') as f:
        block3_data = json.load(f)

    print("=" * 60)
    print("ADDING MISSING QUESTIONS TO BLOCK 3")
    print("=" * 60)

    for q_num, q_data in sorted(missing_block3.items()):
        add_missing_question(
            block3_data["questions"],
            q_num,
            q_data,
            3,
            BLOCK_3_ANSWERS,
            BLOCK_3_IMAGES,
            81
        )

    block3_data["metadata"]["total_questions"] = len(block3_data["questions"])

    with open(block3_file, 'w', encoding='utf-8') as f:
        json.dump(block3_data, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Updated Block 3: {len(block3_data['questions'])} questions\n")

    # Update combined file
    print("=" * 60)
    print("UPDATING COMBINED FILE")
    print("=" * 60)

    block1_file = output_dir / "usmle_questions_block1.json"
    with open(block1_file, 'r', encoding='utf-8') as f:
        block1_data = json.load(f)

    all_questions = block1_data['questions'] + block2_data['questions'] + block3_data['questions']

    complete_output = {
        "metadata": {
            "source": "USMLE Step 1 Sample Test Questions",
            "date": "January 2024",
            "total_questions": len(all_questions),
            "blocks": 3,
            "block_1": "Questions 1-40 (40 questions)",
            "block_2": "Questions 41-80 (40 questions)",
            "block_3": "Questions 81-119 (39 questions)",
            "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)",
            "extraction_date": "February 1, 2026",
            "note": "Complete extraction of all 119 questions from Blocks 1, 2, and 3"
        },
        "questions": all_questions
    }

    complete_file = output_dir / "usmle_questions_complete.json"
    with open(complete_file, 'w', encoding='utf-8') as f:
        json.dump(complete_output, f, indent=2, ensure_ascii=False)

    print(f"✓ Saved complete file: {len(all_questions)} total questions\n")

    print("=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)
    print(f"Block 1: {len(block1_data['questions'])} questions")
    print(f"Block 2: {len(block2_data['questions'])} questions")
    print(f"Block 3: {len(block3_data['questions'])} questions")
    print(f"TOTAL: {len(all_questions)} questions")
    print("=" * 60)
    print("\n✓ EXTRACTION COMPLETE!")

if __name__ == "__main__":
    main()
