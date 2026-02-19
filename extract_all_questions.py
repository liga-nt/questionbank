import json
from pathlib import Path

# Create directories for output
output_dir = Path("/Users/npresnall/questionbank/extracted_questions")
images_dir = output_dir / "images"
output_dir.mkdir(exist_ok=True)
images_dir.mkdir(exist_ok=True)

# All questions extracted from the USMLE Step 1 PDF
questions = [
    # BLOCK 1 (Questions 1-40)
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
        "image_reference": "q002_skin_photograph.jpg"
    },
    {
        "id": 3,
        "block": 1,
        "question_text": "A 50-year-old man comes to the office because of a 2-month history of increasing daytime somnolence. He has obstructive sleep apnea for which he has only intermittently used a continuous positive airway pressure device. He is 170 cm (5 ft 7 in) tall and weighs 181 kg (400 lb); BMI is 63 kg/m². His temperature is 37°C (98.6°F), pulse is 100/min, respirations are 12/min, and blood pressure is 135/80 mm Hg. Physical examination shows a gray-blue tinge to the lips, earlobes, and nail beds. Cardiac examination shows no other abnormalities. Arterial blood gas analysis on room air shows a pH of 7.31, PCO2 of 70 mm Hg, and PO2 of 50 mm Hg. Which of the following additional findings would be most likely in this patient?",
        "options": [
            {"letter": "A", "text": "Decreased serum bicarbonate concentration"},
            {"letter": "B", "text": "Increased hemoglobin concentration"},
            {"letter": "C", "text": "Increased total lung capacity"},
            {"letter": "D", "text": "Left ventricular hypertrophy"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 4,
        "block": 1,
        "question_text": "A 32-year-old man comes to the office because of a 1-day history of cough productive of small amounts of blood and a 2-day history of shortness of breath and swelling of his ankles. He also has a 2-week history of progressive fatigue and episodes of dark urine. He has no history of major medical illness and takes no medications. His temperature is 37°C (98.6°F), pulse is 90/min, respirations are 18/min, and blood pressure is 175/110 mm Hg. Pulse oximetry on room air shows an oxygen saturation of 91%. Diffuse inspiratory crackles are heard over all lung bases. There is 2+ pitting edema of both ankles. Results of laboratory studies show Hemoglobin 8.9 g/dL, Hematocrit 27%, Serum Urea nitrogen 55 mg/dL, Creatinine 2.9 mg/dL, Urine RBC 20–40/hpf. Urinalysis also shows some dysmorphic RBCs and rare RBC casts. Examination of a kidney biopsy specimen shows crescentic glomerulonephritis and linear deposition of IgG along the glomerular capillaries. This patient most likely has antibodies directed against which of the following antigens?",
        "options": [
            {"letter": "A", "text": "Collagen"},
            {"letter": "B", "text": "Double-stranded DNA"},
            {"letter": "C", "text": "Nucleolar protein"},
            {"letter": "D", "text": "Phospholipid"},
            {"letter": "E", "text": "Proteins in neutrophil cytoplasm"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 5,
        "block": 1,
        "question_text": "A 5-year-old girl is brought to the emergency department because of a 2-day history of fever, urinary urgency, and burning pain with urination. She has had four similar episodes during the past year. A diagnosis of urinary tract infection is made. Subsequent renal ultrasonography shows one large U-shaped kidney. Which of the following is the most likely embryologic origin of this patient's condition?",
        "options": [
            {"letter": "A", "text": "Failure of the kidneys to rotate 90 degrees medially"},
            {"letter": "B", "text": "Failure of normal kidney ascent"},
            {"letter": "C", "text": "Failure of one ureteric bud to develop normally"},
            {"letter": "D", "text": "Fusion of the inferior poles of the metanephros during ascent"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 6,
        "block": 1,
        "question_text": "A 78-year-old man comes to the office for a follow-up examination. He was discharged from the hospital 1 week ago after being treated for a nontuberculous mycobacterial infection. He started treatment with ciprofloxacin and rifampin at that time. He also has hypertension and underwent placement of a mechanical aortic valve 6 years ago for aortic stenosis. Other current medications are hydrochlorothiazide, lisinopril, and warfarin. His warfarin dose was doubled 4 days ago. He says that he is trying to follow a healthier diet. He drinks two 12-oz beers daily. Results of laboratory studies done 4 days ago and today show: 4 Days Ago - Prothrombin time 11 sec (INR=1), Partial thromboplastin time 29 sec; Today - Prothrombin time 11.2 sec (INR=1.1), Partial thromboplastin time 27 sec. Which of the following is the most likely cause of this patient's laboratory findings?",
        "options": [
            {"letter": "A", "text": "Decreased protein binding"},
            {"letter": "B", "text": "Eradication of gut flora"},
            {"letter": "C", "text": "Increased alcohol intake"},
            {"letter": "D", "text": "Increased vegetable consumption"},
            {"letter": "E", "text": "Induction of cytochrome enzymes"}
        ],
        "correct_answer": "E",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 7,
        "block": 1,
        "question_text": "A 32-year-old man comes to the office because of a 2-week history of fever and throat pain. He is 173 cm (5 ft 8 in) tall and weighs 63 kg (140 lb); BMI is 21 kg/m². His pulse is 110/min, respirations are 16/min, and blood pressure is 98/68 mm Hg. Physical examination shows scattered 2- to 4-cm lymph nodes in the neck, axillae, and inguinal regions. There is a bilateral tonsillar exudate but no ulcerations. Results of laboratory studies show: Hemoglobin 9.6 g/dL, Hematocrit 29%, Leukocyte count 1500/mm³, Platelet count 60,000/mm³. A heterophile antibody test result is negative. Which of the following is the most likely diagnosis?",
        "options": [
            {"letter": "A", "text": "Epstein-Barr virus infection"},
            {"letter": "B", "text": "Gonococcal pharyngitis"},
            {"letter": "C", "text": "HIV infection"},
            {"letter": "D", "text": "Lymphogranuloma venereum infection"},
            {"letter": "E", "text": "Streptococcal pharyngitis"}
        ],
        "correct_answer": "C",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 8,
        "block": 1,
        "question_text": "A 50-year-old man comes to the office for a follow-up examination. He has a 2-month history of headache and shortness of breath with exertion. He also has hypertension treated with hydrochlorothiazide for the past 2 years. His blood pressure is 180/105 mm Hg. Ophthalmoscopic examination is most likely to show which of the following in this patient?",
        "options": [
            {"letter": "A", "text": "Arteriovenous nicking"},
            {"letter": "B", "text": "Melanocytes in the uvea"},
            {"letter": "C", "text": "Optic neuritis"},
            {"letter": "D", "text": "Posterior subcapsular cataracts"},
            {"letter": "E", "text": "Tractional retinal detachment"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 9,
        "block": 1,
        "question_text": "A 65-year-old woman with a history of rheumatic mitral valve disease is brought to the emergency department 30 minutes after the sudden onset of right-sided weakness and inability to speak. Neurologic examination shows weakness of the right lower side of the face and difficulty swallowing. Muscle strength is 3/5 on the right side. She can understand what is said to her, but she cannot repeat words or answer questions. An ECG shows atrial fibrillation. The most likely cause of the neurologic findings in this patient is occlusion of which of the following labeled arteries in the photograph of a normal brain?",
        "options": [
            {"letter": "A", "text": "A"},
            {"letter": "B", "text": "B"},
            {"letter": "C", "text": "C"},
            {"letter": "D", "text": "D"},
            {"letter": "E", "text": "E"}
        ],
        "correct_answer": "D",
        "has_image": True,
        "image_reference": "q009_brain_arteries.jpg"
    },
    {
        "id": 10,
        "block": 1,
        "question_text": "A 51-year-old man with a 10-year history of gastroesophageal reflux and suspected Barrett esophagus comes to the office because his omeprazole dose 'doesn't work around the Christmas holidays.' He states that he prides himself on having a large appetite and 'holding his liquor' during the holidays. He currently takes the maximum dose of omeprazole. Which of the following is the most appropriate initial action by the physician?",
        "options": [
            {"letter": "A", "text": "Ask the patient how much he is eating and drinking during the holidays"},
            {"letter": "B", "text": "Explain the hazards of untreated reflux in the presence of Barrett esophagus"},
            {"letter": "C", "text": "Order an upper endoscopy"},
            {"letter": "D", "text": "Refer the patient to a gastroenterologist"},
            {"letter": "E", "text": "Switch the omeprazole to pantoprazole"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 11,
        "block": 1,
        "question_text": "A 60-year-old man comes to the office because of weakness, tingling of his hands and feet, irritability, and forgetfulness for 4 months. Physical examination shows pallor, weakness, and spasticity. Deep tendon reflexes are increased. Sensation to vibration is absent in the lower extremities. Laboratory studies show megaloblastic anemia, serum antiparietal cell antibodies, and increased serum concentrations of methylmalonic acid and total homocyst(e)ine. The synthesis of which of the following amino acids is most likely impaired in this patient?",
        "options": [
            {"letter": "A", "text": "Cysteine"},
            {"letter": "B", "text": "Glutamine"},
            {"letter": "C", "text": "Methionine"},
            {"letter": "D", "text": "Phenylalanine"},
            {"letter": "E", "text": "Tyrosine"}
        ],
        "correct_answer": "C",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 12,
        "block": 1,
        "question_text": "A 65-year-old woman comes to the office for a follow-up examination 1 year after she underwent operative resection of the right colon and chemotherapy for stage III colon cancer. She reports fatigue. Physical examination shows no abnormalities. A staging CT scan of the chest and abdomen shows five new 2- to 3-cm masses in the liver and both lungs. This patient's cancer most likely spread to the lungs via which of the following structures?",
        "options": [
            {"letter": "A", "text": "Inferior mesenteric vein"},
            {"letter": "B", "text": "Inferior vena cava"},
            {"letter": "C", "text": "Left colic vein"},
            {"letter": "D", "text": "Middle colic artery"},
            {"letter": "E", "text": "Pulmonary vein"},
            {"letter": "F", "text": "Superior mesenteric artery"},
            {"letter": "G", "text": "Superior vena cava"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 13,
        "block": 1,
        "question_text": "A 26-year-old man comes to the office because of a 1-week history of increased urinary frequency accompanied by excessive thirst. He says he has been urinating hourly. Physical examination shows no abnormalities. Serum chemistry studies are within the reference ranges. Urine osmolality is 50 mOsmol/kg H2O. After administration of ADH (vasopressin), his urine osmolality is within the reference range. The most likely cause of this patient's symptoms is dysfunction of which of the following structures?",
        "options": [
            {"letter": "A", "text": "Anterior pituitary gland"},
            {"letter": "B", "text": "Bowman capsule"},
            {"letter": "C", "text": "Glomerulus"},
            {"letter": "D", "text": "Hypophysial portal system"},
            {"letter": "E", "text": "Loop of Henle"},
            {"letter": "F", "text": "Supraoptic nucleus"}
        ],
        "correct_answer": "F",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 14,
        "block": 1,
        "question_text": "A 52-year-old woman comes to the office because of a 6-month history of intermittent headaches. Sometimes the pain improves when the patient lies down in a quiet room. Her temperature is 37.5°C (99.5°F), pulse is 86/min, respirations are 16/min, and blood pressure is 154/100 mm Hg. The lungs are clear. Cardiac examination shows the point of maximal impulse displaced to the left and occasional skipped beats; there are no murmurs or rubs. There is no S3. Resting electrocardiography shows left axis deviation with R waves greater than 30 mm in leads V5 through V6. Which of the following processes best explains the development of the left ventricular abnormalities in this patient?",
        "options": [
            {"letter": "A", "text": "Excessive accumulation of glycogen"},
            {"letter": "B", "text": "Fibrosis of intraventricular conduction pathways"},
            {"letter": "C", "text": "Increased synthesis of contractile filaments"},
            {"letter": "D", "text": "Misfolding and aggregation of cytoskeletal proteins"},
            {"letter": "E", "text": "Myocyte hyperplasia as a result of induction of embryonic genes"}
        ],
        "correct_answer": "C",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 15,
        "block": 1,
        "question_text": "A 53-year-old man comes to the physician because of a dry scaly rash on his body for the past year. He has had a 15-kg (33-lb) weight loss during the past year. He is 178 cm (5 ft 10 in) tall and now weighs 54 kg (120 lb); BMI is 17 kg/m². His stools have a large volume and float. Which of the following nutrient deficiencies is most likely?",
        "options": [
            {"letter": "A", "text": "Magnesium"},
            {"letter": "B", "text": "Vitamin A"},
            {"letter": "C", "text": "Vitamin B12 (cobalamin)"},
            {"letter": "D", "text": "Vitamin C"},
            {"letter": "E", "text": "Zinc"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 16,
        "block": 1,
        "question_text": "Serum LDL-cholesterol concentrations are measured in blood samples collected from 25 healthy volunteers. The data follow a normal distribution. The mean and standard deviation for this group are 130 mg/dL and 25 mg/dL, respectively. The standard error of the mean is 5.0. With a 95% confidence level, the true mean for the population from which this sample was drawn falls within which of the following ranges (in mg/dL)?",
        "options": [
            {"letter": "A", "text": "105-155"},
            {"letter": "B", "text": "120-140"},
            {"letter": "C", "text": "125-135"},
            {"letter": "D", "text": "128-132"},
            {"letter": "E", "text": "129-131"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 17,
        "block": 1,
        "question_text": "A 39-year-old man comes to the physician because of a 6-month history of progressive shortness of breath. He has had a cough productive of white sputum for 2 years. He smoked 1 pack of cigarettes daily for 16 years but quit 10 years ago. He is in mild respiratory distress with pursed lips and a barrel chest; he is using the accessory muscles of respiration. Breath sounds are distant and crackles are present in the lower lung fields bilaterally. Pulmonary function tests show a decreased FEV1:FVC ratio, increased residual volume, and decreased diffusion capacity. An x-ray of the chest shows hyperinflation and hypertranslucency of the lower lobes of both lungs. Which of the following is the most likely diagnosis?",
        "options": [
            {"letter": "A", "text": "Asthma"},
            {"letter": "B", "text": "Bronchiectasis"},
            {"letter": "C", "text": "Chronic pulmonary fibrosis"},
            {"letter": "D", "text": "Cystic fibrosis"},
            {"letter": "E", "text": "Emphysema"}
        ],
        "correct_answer": "E",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 18,
        "block": 1,
        "question_text": "Investigators conduct a study that evaluates the effect of finasteride on the incidence of prostate cancer in 500 patients. The investigators recruit an additional 1000 patients for the study. Which of the following effects will this have on the research study?",
        "options": [
            {"letter": "A", "text": "Greater chance of a Type I error"},
            {"letter": "B", "text": "Greater chance of a Type II error"},
            {"letter": "C", "text": "Less chance of a Type I error"},
            {"letter": "D", "text": "Less chance of a Type II error"},
            {"letter": "E", "text": "Impossible to predict"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 19,
        "block": 1,
        "question_text": "An 82-year-old woman has a 7-month history of increasing indigestion, upper abdominal bloating, and early satiety. Photomicrographs of her gastric wall are shown: A is a hematoxylin and eosin stain; B is a mucin stain; C is an immunostain for cytokeratin. Which of the following is most likely to have decreased expression in these cells?",
        "options": [
            {"letter": "A", "text": "Cathepsin D"},
            {"letter": "B", "text": "Epithelial cadherins"},
            {"letter": "C", "text": "Heparin-binding fibroblast growth factors"},
            {"letter": "D", "text": "Integrins"},
            {"letter": "E", "text": "Type IV collagenase"},
            {"letter": "F", "text": "Vascular endothelial growth factor"}
        ],
        "correct_answer": "B",
        "has_image": True,
        "image_reference": "q019_gastric_wall_photomicrographs.jpg"
    },
    {
        "id": 20,
        "block": 1,
        "question_text": "A 54-year-old woman comes to the physician because she would like to lose weight. She has been on numerous diets in the past with limited success. Both her parents have type 2 diabetes mellitus. She is 160 cm (5 ft 3 in) tall and weighs 69 kg (152 lb); BMI is 27 kg/m². Her blood pressure is 140/90 mm Hg. Fasting serum glucose concentration is 102 mg/dL. Compared with a woman of the same age whose weight is normal, which of the following serum abnormalities is most likely in this patient?",
        "options": [
            {"letter": "A", "text": "Decreased cholesterol excretion"},
            {"letter": "B", "text": "Decreased estrone concentration"},
            {"letter": "C", "text": "Decreased leptin concentration"},
            {"letter": "D", "text": "Increased fasting insulin concentration"},
            {"letter": "E", "text": "Increased growth hormone concentration"},
            {"letter": "F", "text": "Increased thyroid-stimulating hormone concentration"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 21,
        "block": 1,
        "question_text": "A 65-year-old woman is brought to the emergency department because of a 10-minute history of chest tightness and severe pain of her left arm. Physical examination shows jugular venous distention. Crackles are heard over the lung fields. An ECG shows ST-segment elevation greater than 1 mm in leads V4 through V6 and new Q waves. Serum studies show an increased troponin I concentration. Which of the following labeled points in the graph best represents the changes in cardiac function that occurred during the first 10 seconds after the onset of pain in this patient?",
        "options": [
            {"letter": "A", "text": "W → X"},
            {"letter": "B", "text": "W → Y"},
            {"letter": "C", "text": "W → Z"},
            {"letter": "D", "text": "X → W"},
            {"letter": "E", "text": "X → Y"},
            {"letter": "F", "text": "X → Z"},
            {"letter": "G", "text": "Z → W"},
            {"letter": "H", "text": "Z → X"},
            {"letter": "I", "text": "Z → Y"}
        ],
        "correct_answer": "C",
        "has_image": True,
        "image_reference": "q021_cardiac_output_graph.jpg"
    },
    {
        "id": 22,
        "block": 1,
        "question_text": "A previously healthy 33-year-old woman is brought to the emergency department by the Secret Service for stalking the president of the USA for 2 months. She claims to be married to the president's twin brother and states that the president just had his twin kidnapped to avoid competition. She speaks rapidly and is difficult to interrupt. Her associations are often loose. She says, 'I haven't slept for days, but I won't even try to sleep until my husband is rescued. God has been instructing me to take over the White House. I can't wait to be reunited with my husband. I hear his voice telling me what to do.' When asked about drug use, she says she uses only natural substances. She refuses to permit blood or urine tests, saying, 'I don't have time to wait for the results.' Which of the following is the most likely diagnosis?",
        "options": [
            {"letter": "A", "text": "Bipolar disorder, manic, with psychotic features"},
            {"letter": "B", "text": "Brief psychotic disorder"},
            {"letter": "C", "text": "Delusional disorder"},
            {"letter": "D", "text": "Psychotic disorder due to general medical condition"},
            {"letter": "E", "text": "Schizophrenia"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 23,
        "block": 1,
        "question_text": "In informing a couple that their newborn has Down syndrome, there is a specific, relatively limited amount of information that the consulting physician should give immediately. The rest can be discussed at a later time. Which of the following best explains the purpose of using this approach to disclosure?",
        "options": [
            {"letter": "A", "text": "Allowing the couple's primary care physician to discuss most of the information with them"},
            {"letter": "B", "text": "Allowing the parents time to tell other family members"},
            {"letter": "C", "text": "Delaying parental distress until the information is completely disclosed"},
            {"letter": "D", "text": "Disclosing the most important information so that it can be understood as fully as possible"},
            {"letter": "E", "text": "Influencing the parents' course of action about what is medically most appropriate"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 24,
        "block": 1,
        "question_text": "A 62-year-old man comes to the physician because of a 6-month history of urinary hesitancy and dribbling after urination. He has to urinate two to three times nightly. Physical examination shows a diffusely enlarged, firm, and nontender prostate. Which of the following is most likely to have contributed to the development of this patient's condition?",
        "options": [
            {"letter": "A", "text": "Activation of the α1-adrenergic receptor"},
            {"letter": "B", "text": "Conversion of testosterone to dihydrotestosterone"},
            {"letter": "C", "text": "Conversion of testosterone to estradiol"},
            {"letter": "D", "text": "Inhibition of the α1-adrenergic receptor"},
            {"letter": "E", "text": "Production of prostate-specific antigen"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 25,
        "block": 1,
        "question_text": "A 19-year-old man who is in the US Army is brought to the emergency department 45 minutes after he sustained a knife wound to the right side of his chest during an altercation. He has no history of major medical illness and takes no medications. His temperature is 36.9°C (98.4°F), pulse is 110/min, respirations are 24/min, and blood pressure is 114/76 mm Hg. Pulse oximetry on room air shows an oxygen saturation of 94%. On physical examination, the trachea appears to be shifted to the left. Pulmonary examination of the right chest is most likely to show which of the following findings? [Fremitus, Percussion, Breath Sounds]",
        "options": [
            {"letter": "A", "text": "Decreased, dull, decreased"},
            {"letter": "B", "text": "Decreased, hyperresonant, decreased"},
            {"letter": "C", "text": "Decreased, hyperresonant, dull"},
            {"letter": "D", "text": "Increased, dull, bronchial"},
            {"letter": "E", "text": "Increased, dull, decreased"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 26,
        "block": 1,
        "question_text": "A 34-year-old man comes to the office because of a 1-month history of diarrhea. He has a history of pheochromocytoma treated 2 years ago. His mother is being treated for a tumor of her parathyroid gland. He has no other history of major medical illness and takes no medications. His temperature is 37.0°C (98.6°F), pulse is 84/min, respirations are 10/min, and blood pressure is 120/75 mm Hg. Pulse oximetry on room air shows an oxygen saturation of 97%. Vital signs are within normal limits. Physical examination shows a 3-cm, palpable mass on the right side of the neck. A biopsy specimen of the mass shows a neuroendocrine neoplasm of parafollicular cell origin. The most likely cause of the findings in this patient is a mutation in which of the following types of genes?",
        "options": [
            {"letter": "A", "text": "Cell cycle regulation gene"},
            {"letter": "B", "text": "DNA mismatch repair gene"},
            {"letter": "C", "text": "Metastasis suppressor gene"},
            {"letter": "D", "text": "Proto-oncogene"},
            {"letter": "E", "text": "Tumor suppressor gene"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 27,
        "block": 1,
        "question_text": "A 56-year-old man is brought to the emergency department by his wife 30 minutes after he had severe upper back pain and hoarseness before becoming comatose. He has hypertension treated with hydrochlorothiazide. His temperature is 37°C (98.6°F), pulse is 100/min, and blood pressure is 160/80 mm Hg in the right arm and 100/60 mm Hg in the left arm. Ophthalmologic examination shows ptosis and miosis of the left eye. There is anhidrosis of the left side of the forehead, right hemiplegia, and a decreased left radial pulse. A chest x-ray shows a widened mediastinum. Which of the following conditions is the most likely cause of these findings?",
        "options": [
            {"letter": "A", "text": "Dissection of the aorta distal to the left subclavian artery"},
            {"letter": "B", "text": "Dissection of the aorta extending into the left carotid artery"},
            {"letter": "C", "text": "Dissection of the aorta extending into the left carotid artery and distal aortic arch"},
            {"letter": "D", "text": "Dissection of the proximal aorta extending into the right subclavian artery"},
            {"letter": "E", "text": "Superior sulcus tumor"},
            {"letter": "F", "text": "Thrombus of the left carotid artery"}
        ],
        "correct_answer": "C",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 28,
        "block": 1,
        "question_text": "A 68-year-old man with alcohol use disorder comes to the office because of a 3-month history of intermittent blood in his urine; he has had no pain. He is a retired laboratory technician from a company that produces naphthylamine. He has smoked 1½ packs of cigarettes daily for 45 years. A CT scan of the abdomen shows a mass in the pelvis of the left kidney. A photograph of the surgically resected kidney is shown. The neoplastic process in this kidney is most likely to be which of the following?",
        "options": [
            {"letter": "A", "text": "Angiomyolipoma"},
            {"letter": "B", "text": "Metastatic melanoma"},
            {"letter": "C", "text": "Nephroblastoma"},
            {"letter": "D", "text": "Oncocytoma"},
            {"letter": "E", "text": "Urothelial carcinoma"}
        ],
        "correct_answer": "E",
        "has_image": True,
        "image_reference": "q028_kidney_specimen.jpg"
    },
    {
        "id": 29,
        "block": 1,
        "question_text": "A 27-year-old woman comes to the emergency department because of a 1-hour history of severe shortness of breath. She has just returned from a cross-country flight. She has a history of borderline hypertension. Her temperature is 36.9°C (98.5°F), pulse is 113/min, respirations are 28/min, and blood pressure is 138/85 mm Hg. Physical examination shows that the right calf has an increased circumference compared with the left calf, and there is tenderness behind the right knee. Which of the following is the most likely underlying cause of this patient's condition?",
        "options": [
            {"letter": "A", "text": "Antithrombin III deficiency"},
            {"letter": "B", "text": "Factor V Leiden mutation"},
            {"letter": "C", "text": "Glanzmann thrombasthenia"},
            {"letter": "D", "text": "Protein C deficiency"},
            {"letter": "E", "text": "von Willebrand disease"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 30,
        "block": 1,
        "question_text": "A 20-year-old woman is brought to the urgent care center because of a 2-month history of progressive weakness of her arms. She also has a 1-week history of moderate back pain and headache. Her only medication is ibuprofen as needed for pain. Muscle strength is 3/5 in the upper extremities. Sensation to pinprick is decreased over the upper extremities. MRI of the spine shows a central syrinx in the cervical spinal cord. It is most appropriate to obtain specific additional history regarding which of the following in this patient?",
        "options": [
            {"letter": "A", "text": "Diet"},
            {"letter": "B", "text": "Family illness"},
            {"letter": "C", "text": "Recent travel"},
            {"letter": "D", "text": "Trauma"},
            {"letter": "E", "text": "Unintended weight loss"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 31,
        "block": 1,
        "question_text": "A 3-year-old boy is brought to the office because of a 2-day history of bulging of his left eye. He says his eye hurts. He has no history of major medical illness or recent trauma to the area, and he receives no medications. Vital signs are within normal limits. Physical examination shows exophthalmos of the left eye. MRI of the brain shows a 2-cm mass involving the ocular muscles of the left eye. A biopsy specimen of the mass shows malignant cells, some of which have striations. Which of the following is the most likely diagnosis?",
        "options": [
            {"letter": "A", "text": "Neuroblastoma"},
            {"letter": "B", "text": "Pheochromocytoma"},
            {"letter": "C", "text": "Retinoblastoma"},
            {"letter": "D", "text": "Rhabdomyosarcoma"},
            {"letter": "E", "text": "Thyroid cancer"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 32,
        "block": 1,
        "question_text": "An 18-year-old woman with sickle cell disease is brought to the emergency department by her parents because of a 2-hour history of severe abdominal pain and nausea. Her parents say that she had a cheeseburger, milk shake, and chocolate bar for lunch. Her temperature is 37°C (98.6°F). Physical examination shows tenderness over the right upper quadrant of the abdomen, radiating to the right shoulder. Ultrasonography of the right upper quadrant of the abdomen shows gallstones. Which of the following is the most likely underlying cause of this patient's current condition?",
        "options": [
            {"letter": "A", "text": "Decreased hepatic secretion of lecithin"},
            {"letter": "B", "text": "Decreased reabsorption of bile salts"},
            {"letter": "C", "text": "High ratio of cholesterol to bile acids in bile"},
            {"letter": "D", "text": "Infestation with parasites secreting β-glucuronidase"},
            {"letter": "E", "text": "Overload of unconjugated bilirubin"}
        ],
        "correct_answer": "E",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 33,
        "block": 1,
        "question_text": "In a sample of 100 individuals, the mean leukocyte count is 7500/mm³, with a standard deviation of 1000/mm³. If the leukocyte counts in this population follow a normal (gaussian) distribution, approximately 50% of individuals will have which of the following total leukocyte counts?",
        "options": [
            {"letter": "A", "text": "5500–9500/mm³"},
            {"letter": "B", "text": "<6500/mm³ or >8500/mm³"},
            {"letter": "C", "text": "6500–8500/mm³"},
            {"letter": "D", "text": "<7500/mm³"},
            {"letter": "E", "text": ">9500/mm³"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 34,
        "block": 1,
        "question_text": "A previously healthy 52-year-old woman comes to the physician because of a 2-month history of fatigue, constipation, and frequent urination. Her temperature is 37.1°C (98.8°F), pulse is 80/min, respirations are 14/min, and blood pressure is 140/90 mm Hg. Diffuse crackles are heard bilaterally. Her serum calcium concentration is 11.1 mg/dL, and serum parathyroid hormone concentration is decreased. A chest x-ray shows bilateral hilar lymphadenopathy and interstitial infiltrates. Which of the following is the most likely cause of this patient's hypercalcemia?",
        "options": [
            {"letter": "A", "text": "Calcitriol production by activated macrophages"},
            {"letter": "B", "text": "Local resorption of bone by metastases"},
            {"letter": "C", "text": "Parathyroid hormone-related peptide secretion"},
            {"letter": "D", "text": "Secretion of parathyroid hormone"},
            {"letter": "E", "text": "Secretion of thyroid-stimulating hormone"}
        ],
        "correct_answer": "A",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 35,
        "block": 1,
        "question_text": "A 55-year-old woman comes to the clinic because of a 2-month history of increasingly severe vaginal pain and itching during sexual intercourse. She avoids intercourse with her husband because of the symptoms. She has been in a monogamous relationship with her husband for the past 25 years. She has type 2 diabetes mellitus. Her vital signs are within normal limits. Pelvic examination shows edematous and erythematous vaginal mucosa with white discharge. A photomicrograph of a vaginal smear is shown. Which of the following is the most likely causal infectious agent?",
        "options": [
            {"letter": "A", "text": "Candida albicans"},
            {"letter": "B", "text": "Chlamydia trachomatis"},
            {"letter": "C", "text": "Herpes simplex virus"},
            {"letter": "D", "text": "Human papillomavirus"},
            {"letter": "E", "text": "Trichomonas vaginalis"}
        ],
        "correct_answer": "A",
        "has_image": True,
        "image_reference": "q035_vaginal_smear.jpg"
    },
    {
        "id": 36,
        "block": 1,
        "question_text": "A 24-year-old woman is brought to the physician 1 month after she was involved in a motor vehicle collision that left her weak and unable to walk. Physical examination shows weakness of both hands and atrophy of the intrinsic hand muscles bilaterally. There is weakness and increased muscle tone of the lower extremities on passive range of motion. Deep tendon reflexes are normal at the biceps and triceps bilaterally and are increased at the knees and ankles. Babinski sign is present bilaterally. Sensation to pinprick is absent at and below the level of the clavicles. The lesion in this patient is most likely located at which of the following spinal cord levels?",
        "options": [
            {"letter": "A", "text": "C5"},
            {"letter": "B", "text": "C7"},
            {"letter": "C", "text": "T1"},
            {"letter": "D", "text": "T3"},
            {"letter": "E", "text": "T5"}
        ],
        "correct_answer": "C",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 37,
        "block": 1,
        "question_text": "A 45-year-old man is brought to the emergency department 30 minutes after the sudden onset of crushing chest pain. His father, maternal aunt, and paternal uncle all died of myocardial infarctions under the age of 50 years. Physical examination shows tendinous xanthomas on the hands and thickened Achilles tendons. Serum lipid studies show a total cholesterol concentration of 410 mg/dL, HDL-cholesterol concentration of 30 mg/dL, and triglyceride concentration of 140 mg/dL. The diagnosis of myocardial infarction is made. This patient most likely has a deficiency of which of the following?",
        "options": [
            {"letter": "A", "text": "Apo B48"},
            {"letter": "B", "text": "Apo C"},
            {"letter": "C", "text": "HMG-CoA reductase activity"},
            {"letter": "D", "text": "LDL receptor"},
            {"letter": "E", "text": "Lipoprotein lipase activity"}
        ],
        "correct_answer": "D",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 38,
        "block": 1,
        "question_text": "A previously healthy 19-year-old man is brought to the emergency department 30 minutes after he collapsed while playing softball. He had severe, sharp, upper back pain prior to the game. He is 196 cm (6 ft 5 in) tall. His temperature is 37°C (98.6°F), pulse is 130/min, respirations are 24/min, and blood pressure is 80/50 mm Hg. Physical examination shows pallor and no jugular venous distention. Breath sounds are clear. The carotid pulses are weak. A grade 4/6, late diastolic murmur is heard at the lower left sternal border. Which of the following is the most likely cause of this patient's cardiac findings?",
        "options": [
            {"letter": "A", "text": "Atrial septal defect"},
            {"letter": "B", "text": "Mitral stenosis"},
            {"letter": "C", "text": "Papillary muscle rupture"},
            {"letter": "D", "text": "Perforated tricuspid valve"},
            {"letter": "E", "text": "Stretched aortic anulus"}
        ],
        "correct_answer": "E",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 39,
        "block": 1,
        "question_text": "A 27-year-old woman is brought to the emergency department because of a 2-week history of double vision. Neurologic examination shows that the left eye does not adduct past the midline on horizontal gaze when the patient looks to the right. Leftward horizontal gaze is normal. This patient's ocular movement deficit is most likely caused by damage to which of the following structures?",
        "options": [
            {"letter": "A", "text": "Left abducens nerve"},
            {"letter": "B", "text": "Left medial longitudinal fasciculus"},
            {"letter": "C", "text": "Left nucleus of the abducens nerve"},
            {"letter": "D", "text": "Right abducens nerve"},
            {"letter": "E", "text": "Right medial longitudinal fasciculus"},
            {"letter": "F", "text": "Right nucleus of the abducens nerve"}
        ],
        "correct_answer": "B",
        "has_image": False,
        "image_reference": None
    },
    {
        "id": 40,
        "block": 1,
        "question_text": "A 45-year-old woman is recovering from acute respiratory distress syndrome secondary to gallstone pancreatitis. A drawing of the alveolar wall is shown. Which of the following labeled cells will most likely proliferate and reestablish the injured epithelial layer in this patient?",
        "options": [
            {"letter": "A", "text": "A"},
            {"letter": "B", "text": "B"},
            {"letter": "C", "text": "C"},
            {"letter": "D", "text": "D"},
            {"letter": "E", "text": "E"}
        ],
        "correct_answer": "D",
        "has_image": True,
        "image_reference": "q040_alveolar_wall_diagram.jpg"
    }
]

# I'll continue with Block 2 and 3 in the next part...
# For now, let me save what we have

output_structure = {
    "metadata": {
        "source": "USMLE Step 1 Sample Test Questions",
        "date": "January 2024",
        "total_questions": 119,
        "blocks": 3,
        "copyright": "Federation of State Medical Boards of the United States, Inc. (FSMB), and National Board of Medical Examiners® (NBME®)",
        "note": "This extraction contains questions 1-40 from Block 1. Additional questions from Blocks 2 and 3 to be added."
    },
    "questions": questions
}

# Save to JSON file
output_file = output_dir / "usmle_questions_block1.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(output_structure, f, indent=2, ensure_ascii=False)

print(f"✓ Block 1 questions (1-40) extracted to: {output_file}")
print(f"✓ Images directory created at: {images_dir}")
print(f"\n📊 Summary:")
print(f"  - Questions extracted: {len(questions)}")
print(f"  - Questions with images: {sum(1 for q in questions if q['has_image'])}")
print(f"\n📸 Images to extract from PDF:")
for q in questions:
    if q['has_image']:
        print(f"  - Q{q['id']}: {q['image_reference']}")
print(f"\n⏳ Next: Extract Blocks 2 (Q41-80) and 3 (Q81-119)")
