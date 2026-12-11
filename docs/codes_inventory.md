# Diagnosis, procedure, and medication codes (syllabus)

This inventory summarizes representative diagnosis, procedure, and medication terminology used or proposed for Sepsis-SAGE and CardioGuard. It is a teaching reference, not a licensed terminology server. Listing a code does not imply that the associated recognition, diagnosis-support, or medication-safety functionality has been implemented or clinically validated.

| Track | ICD-10 (examples) | Procedures / CPT | RxNorm examples | Source note |
|---|---|---|---|---|
| Sepsis-SAGE | A41.x, R65.20, R65.21 | Ventilation / airway / central line (ICD-10-PCS); endotracheal airway insertion (`0BH17EZ`) | Norepinephrine, vancomycin | Diagnosis and medication examples may be mapped from full MIMIC-IV data; `0BH17EZ` is documented in configuration but was not evaluated in the teaching cases. |
| CardioGuard | I10, E11.x, I25.x | `80061` lipid panel, `83036` HbA1c (CPT) | Simvastatin, lisinopril, metformin; losartan (ingredient RxCUI `52175`) | Losartan is documented for the proposed ACE inhibitor–ARB interaction vignette; medication-safety checks are not implemented in the evaluated pipeline. |

## Challenge — Additional Procedure and Medication Codes

### Sepsis-SAGE — additional procedure

**Endotracheal airway insertion** is documented using ICD-10-PCS code **`0BH17EZ`** (*Insertion of Endotracheal Airway into Trachea, Via Natural or Artificial Opening*). The code is listed in `config/config.yaml`, but this procedure was not used in the evaluated teaching cases. It is retained as an example of information that a future Diagnosis Support Agent could recognize; its inclusion does not imply that procedure detection is operational.

### CardioGuard — additional medication

**Losartan** is an angiotensin II receptor blocker (ARB). Its **ingredient-level RxNorm concept identifier (RxCUI) is `52175`**. Losartan is referenced in project documentation for a proposed medication-safety vignette involving concurrent use of an ARB and an ACE inhibitor such as lisinopril. Because no dose or formulation is specified, the ingredient-level RxCUI is appropriate; a particular product or strength would have a different RxCUI. The Treatment and Medication Safety Agent has not yet been implemented, and this interaction was not evaluated in the reported pipeline results.

## Code sources

- **ICD-10-PCS `0BH17EZ`:** [Agency for Healthcare Research and Quality (AHRQ), ICD-10-CM/PCS specifications, 2025](https://qualityindicators.ahrq.gov/Downloads/Modules/PSI/V2025/TechSpecs/PSI_11_Postoperative_Respiratory_Failure_Rate.pdf). ICD-10-PCS is maintained by the Centers for Medicare & Medicaid Services (CMS); see also the [CMS ICD-10-PCS tables and index](https://www.cms.gov/files/document/icd-10-pcs-2017-tables-and-index-pdf.pdf).
- **RxNorm losartan `52175`:** [RxNorm concept entry for losartan](https://bioportal.bioontology.org/ontologies/RXNORM?conceptid=52175&p=classes), sourced from the U.S. National Library of Medicine's RxNorm terminology; see [NLM RxNorm overview](https://www.nlm.nih.gov/research/umls/rxnorm/index.html).

**Implementation note:** The procedure and medication examples above document terminology coverage and proposed teaching scenarios. They should not be presented as evidence of implemented diagnosis support, automated prescribing, drug-interaction checking, or clinical validation.
