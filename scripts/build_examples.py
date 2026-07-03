"""Generate the example-policy library used by the app.

The set spans all of the content types in the assessment topic:
  - coverage policy        (Screening Colonoscopy, Screening Mammography)
  - coding policy          (Units-of-Service / Medically Unlikely Edits)
  - clinical guideline     (Diabetic Retinal Eye Exam)
  - payer-provider contract(Summit Health Plan reimbursement terms)

For each example it writes <id>_v1.txt/.pdf and <id>_v2.txt/.pdf into
backend/sample_data/examples/, plus an examples.json manifest. Claims are NOT
authored here — they are generated from each extracted rule at run time, so they
always match the fields the model actually uses.

Run from the repo root:  python scripts/build_examples.py
"""
import json
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "backend" / "sample_data" / "examples"
OUT.mkdir(parents=True, exist_ok=True)

CATEGORY = {
    "coverage_policy": "Coverage policy",
    "coding_policy": "Coding policy",
    "clinical_guideline": "Clinical guideline",
    "payer_provider_contract": "Payer–provider contract",
}

COLON_V1 = """MEDICAL COVERAGE POLICY
Title: Screening Colonoscopy for Colorectal Cancer
Policy ID: CP-GI-014    Version: 1.0    Effective: 2018-01-01

1. Description
Colorectal cancer screening via colonoscopy is a preventive service intended to
detect colorectal cancer and precancerous polyps in asymptomatic members.

2. Covered Procedure Codes
This policy applies to screening colonoscopy billed under CPT 45378 and HCPCS G0121.

3. Coverage Criteria
3.1 Average-risk members
A screening colonoscopy is covered for average-risk members who are 50 years of age
and older, once every 120 months (10 years).

3.2 High-risk members
For members at high risk of colorectal cancer, a screening colonoscopy is covered
once every 24 months.

4. Limitations
A screening colonoscopy is not covered if a screening colonoscopy was already
performed within the applicable interval described above.
"""
COLON_V2 = (COLON_V1.replace("Version: 1.0    Effective: 2018-01-01",
                             "Version: 2.0    Effective: 2022-01-01")
            .replace("are 50 years of age\nand older", "are 45 years of age\nand older")
            + "\nNote: Per the 2021 USPSTF recommendation, the average-risk start age was lowered from 50 to 45.\n")

MAMMO_V1 = """MEDICAL COVERAGE POLICY
Title: Screening Mammography for Breast Cancer
Policy ID: CP-RAD-031    Version: 1.0    Effective: 2018-01-01

1. Description
Screening mammography is a preventive imaging service to detect breast cancer in
asymptomatic eligible members.

2. Covered Procedure Codes
This policy applies to screening mammography billed under CPT 77067.

3. Coverage Criteria
A screening mammogram is covered for eligible members who are 40 years of age and
older, once every 24 months.

4. Limitations
A screening mammogram is not covered more often than the interval described above.
"""
MAMMO_V2 = (MAMMO_V1.replace("Version: 1.0    Effective: 2018-01-01",
                             "Version: 2.0    Effective: 2023-01-01")
            .replace("once every 24 months", "once every 12 months")
            + "\nNote: Screening frequency was increased to once every 12 months.\n")

CODING_V1 = """MEDICAL CODING POLICY
Title: Units of Service Limits (Medically Unlikely Edits)
Policy ID: CP-CODE-007    Version: 1.0    Effective: 2020-01-01

1. Purpose
This policy defines the maximum units of service allowed per member per day for
selected procedure codes.

2. Unit Limits
2.1 CPT 20610 (arthrocentesis, major joint) is limited to 2 units per member per day.
2.2 CPT 99213 (established patient office visit) is limited to 1 unit per member per day.

3. Adjudication
Claims billed with units exceeding the limit for the code are denied for the units in excess.
"""
CODING_V2 = (CODING_V1.replace("Version: 1.0    Effective: 2020-01-01",
                               "Version: 2.0    Effective: 2023-01-01")
             .replace("limited to 1 unit per member per day", "limited to 2 units per member per day")
             + "\nNote: The per-day unit limit for CPT 99213 was increased from 1 to 2.\n")

GUIDE_V1 = """CLINICAL PRACTICE GUIDELINE
Title: Diabetic Retinal Eye Examination
Policy ID: CP-GL-031    Version: 1.0    Effective: 2019-01-01

1. Recommendation
Members with diabetes should receive a dilated retinal eye examination at least once
every 12 months to screen for diabetic retinopathy.

2. Applicable Code
This guideline applies to retinal imaging billed under CPT 92250.

3. Care Gap
A member with diabetes who has not had a retinal eye examination within the
recommended interval is considered to have an open care gap.
"""
GUIDE_V2 = (GUIDE_V1.replace("Version: 1.0    Effective: 2019-01-01",
                             "Version: 2.0    Effective: 2023-01-01")
            .replace("once\nevery 12 months", "once\nevery 24 months")
            + "\nNote: The recommended interval was extended from 12 to 24 months for stable members.\n")

CONTRACT_V1 = """PAYER-PROVIDER CONTRACT (EXCERPT)
Title: Summit Health Plan - Provider Reimbursement Schedule
Contract ID: SHP-CTR-114    Version: 1.0    Effective: 2021-01-01

1. Reimbursement
For screening colonoscopy (CPT 45378), the Plan shall reimburse the Provider at no
less than $850.00 per procedure.

2. Timely Filing
Claims must be submitted within 90 days of the date of service to be eligible for
payment.

3. Compliance
Claims paid below the contracted rate, or submitted after the timely filing limit,
represent a contract discrepancy.
"""
CONTRACT_V2 = (CONTRACT_V1.replace("Version: 1.0    Effective: 2021-01-01",
                                   "Version: 2.0    Effective: 2024-01-01")
               .replace("within 90 days", "within 60 days")
               + "\nNote: The timely filing limit was shortened from 90 to 60 days.\n")

EXAMPLES = [
    {"id": "colonoscopy", "content_type": "coverage_policy", "has_scan": True,
     "title": "Screening Colonoscopy (Colorectal Cancer)",
     "description": "Average-risk members 50+ every 10 years; high-risk every 2 years. "
                    "Updated version lowers the start age to 45.",
     "v1_text": COLON_V1, "v2_text": COLON_V2},
    {"id": "mammography", "content_type": "coverage_policy", "has_scan": False,
     "title": "Screening Mammography (Breast Cancer)",
     "description": "Eligible members 40+ every 2 years. Updated version allows yearly screening.",
     "v1_text": MAMMO_V1, "v2_text": MAMMO_V2},
    {"id": "coding", "content_type": "coding_policy", "has_scan": False,
     "title": "Units-of-Service Limits (Coding Edit)",
     "description": "Per-day unit caps for procedure codes. Updated version raises the office-visit cap.",
     "v1_text": CODING_V1, "v2_text": CODING_V2},
    {"id": "guideline", "content_type": "clinical_guideline", "has_scan": False,
     "title": "Diabetic Retinal Eye Exam (Guideline)",
     "description": "Members with diabetes should be screened yearly. Updated version extends the interval to 2 years.",
     "v1_text": GUIDE_V1, "v2_text": GUIDE_V2},
    {"id": "contract", "content_type": "payer_provider_contract", "has_scan": False,
     "title": "Provider Reimbursement Terms (Contract)",
     "description": "Minimum reimbursement and a 90-day filing limit. Updated version shortens filing to 60 days.",
     "v1_text": CONTRACT_V1, "v2_text": CONTRACT_V2},
]


def text_to_pdf(text: str, path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(60, 60, page.rect.width - 60, page.rect.height - 60)
    page.insert_textbox(rect, text, fontsize=11, fontname="helv", align=0)
    doc.save(path)
    doc.close()


def main() -> None:
    manifest = {"examples": []}
    for ex in EXAMPLES:
        for ver in ("v1", "v2"):
            (OUT / f"{ex['id']}_{ver}.txt").write_text(ex[f"{ver}_text"], encoding="utf-8")
            text_to_pdf(ex[f"{ver}_text"], OUT / f"{ex['id']}_{ver}.pdf")
        ex = dict(ex)
        ex["category"] = CATEGORY[ex["content_type"]]
        manifest["examples"].append(ex)
    (OUT / "examples.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {len(EXAMPLES)} examples ({len(EXAMPLES) * 4} files + manifest) to {OUT}")


if __name__ == "__main__":
    main()
