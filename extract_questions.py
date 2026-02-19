import json
import re
from pathlib import Path

# Create directories for output
output_dir = Path("/Users/npresnall/questionbank/extracted_questions")
images_dir = output_dir / "images"
output_dir.mkdir(exist_ok=True)
images_dir.mkdir(exist_ok=True)

# Sample questions data structure
questions = []

# Block 1 Questions (manually extracted from the PDF content)
questions_data = [
    {
        "id": 1,
        "block": 1,
        "question_text": "A 14-year-old boy is brought to the emergency department by his parents because of a 1-month history of intermittent right knee pain that has worsened during the past day. He rates his current pain as a 6 on a 10-point scale and says that it worsens when he walks and lessens when he sits. During the past 2 weeks, he has been walking 1 mile daily in preparation for participation in the school marching band. He has not taken any medications for his pain. He sustained a right tibia and fibula fracture at the age of 8 years after a skateboarding accident, which was treated with internal fixation and casting. He has asthma treated with inhaled budesonide daily and inhaled albuterol as needed. His mother has type 2 diabetes mellitus, and his maternal grandmother has osteoporosis. The patient is 170 cm (5 ft 7 in; 77th percentile) tall and weighs 88 kg (195 lb; >95th percentile); BMI is 31 kg/m²(98th percentile). Temperature is 37.0°C (98.6°F), pulse is 95/min, and blood pressure is 130/80 mm Hg. Physical examination shows hyperpigmented, thickened skin at the nape of the neck. There is tenderness to palpation of the anterior aspect of the right hip and limited range of motion on abduction, internal rotation, and flexion of the right hip. The left hip and knees are nontender; range of motion is full in all directions. The remainder of the examination discloses no abnormalities. Which of the following factors in this patient's history most increased his risk for developing this condition?",
        "options": [
            {"letter": "A", "text": "BMI"},
            {"letter": "B", "text": "Family history"},
            {"letter": "C", "text": "Medication use"},
            {"letter": "D", "text": "Previous fractures"},
            {"letter": "E", "text": "Recent physical activity"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 2,
        "block": 1,
        "question_text": "A 14-year-old girl is brought to the office by her mother because of a 3-month history of red bumps on her skin. The patient says the bumps are not itchy or painful but that she finds them embarrassing. She has no history of major medical illness and takes no medications. Her vital signs are within normal limits. Physical examination shows the findings in the photograph. Which of the following is the most likely diagnosis?",
        "options": [
            {"letter": "A", "text": "Eczema"},
            {"letter": "B", "text": "Folliculitis"},
            {"letter": "C", "text": "Hidradenitis"},
            {"letter": "D", "text": "Keratosis pilaris"},
            {"letter": "E", "text": "Urticaria"}
        ],
        "correct_answer": "D",
        "has_image": True,
        "image_reference": "q2_skin_photograph.jpg"
    }
]

# Add more questions following the same pattern...
# For this example, I'll create a template structure

output_structure = {
    "metadata": {
        "source": "USMLE Step 1 Sample Test Questions",
        "date": "January 2024",
        "total_questions": 119,
        "blocks": 3,
        "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)"
    },
    "questions": questions_data
}

# Save to JSON file
output_file = output_dir / "usmle_questions.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(output_structure, f, indent=2, ensure_ascii=False)

print(f"Questions extracted to: {output_file}")
print(f"Images should be saved to: {images_dir}")
print(f"\nJSON structure created with {len(questions_data)} sample questions.")
print("\nNote: This is a template. You'll need to manually extract all 119 questions")
print("and save any images from the PDF to the images directory.")
