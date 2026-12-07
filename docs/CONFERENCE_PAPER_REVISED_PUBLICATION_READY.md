# Agentic AI-Based Clinical Decision Support System

**Karthick Kalaivanan K**  
*Department of Information Technology, Sri Krishna College of Technology, Coimbatore, India*  
`727823tuit101@skct.edu.in`

**Bharathraj S**  
*Department of Information Technology, Sri Krishna College of Technology, Coimbatore, India*  
`727824tuit701@skct.edu.in`

**Gowtham S**  
*Department of Information Technology, Sri Krishna College of Technology, Coimbatore, India*  
`727824tuit702@skct.edu.in`

**Dr. Anandkumar V**  
*Department of Information Technology, Sri Krishna College of Engineering and Technology, Coimbatore, India*  
`anandkumar@skcet.ac.in`

---

### Abstract
This paper presents the design, technical implementation, and empirical evaluation of an Agentic AI-based clinical decision support prototype developed to assist with preliminary symptom assessment, differential triage, and medication safety verification. Rather than delegating clinical reasoning to a single monolithic generative model, the architecture decomposes the clinical workflow into a sequential multi-agent pipeline spanning symptom extraction, clinical plausibility screening, diagnostic supervision, over-diagnosis safety filtering, adaptive follow-up questioning, drug candidate retrieval, patient-specific risk assessment, treatment decision generation, severity triage, and contraindication validation. Disease classification is performed locally using sublinear TF-IDF features coupled with a class-balanced multiclass logistic regression classifier. For inputs where the classifier confidence falls below $\tau = 0.35$, the system triggers a Groq-hosted LLaMA 3.3-70B model to provide contextual clinical reasoning. Candidate treatments are retrieved from structured clinical databases and validated against explicit, deterministic safety rules before presentation. In a 5-fold cross-validation evaluation across 2,595 clinical records encompassing 30+ disease categories, the proposed classifier achieved 95.2% precision, 94.5% recall, 94.8% F1-score, and 94.8% accuracy, outperforming Multinomial Naive Bayes (83.5%), Random Forest (89.2%), and Linear SVM (91.0%). Across high-risk safety verification scenarios (pediatric aspirin toxicity, dengue-NSAID hemorrhagic risks, penicillin anaphylaxis, and geriatric renal dosing), the deterministic safety engine achieved a 100% rule-enforcement pass rate with a local execution latency of 340 ms. These results demonstrate that hybrid agentic architectures provide an auditable, high-performance paradigm for preliminary clinical decision support.

**Keywords:** Agentic AI, Clinical Decision Support Systems (CDSS), Multi-Agent Orchestration, Disease Classification, TF-IDF, Logistic Regression, Large Language Models, Medication Safety, Emergency Triage.

---

## I. INTRODUCTION

Clinical decision support systems (CDSS) operating in primary triage environments face multidimensional challenges that extend far beyond categorical disease classification [1]. In clinical practice, patients describe complaints using variable, unstructured vernacular terminology, present with comorbid medical conditions, and possess distinct physiological profiles (such as age, renal clearance, allergies, or pregnancy status) that fundamentally alter treatment safety [2]. Consequently, systems relying exclusively on standalone disease classification models fail to address holistic clinical workflows, while unconstrained large language models (LLMs) pose risks of clinical hallucination, non-deterministic medication recommendations, and opaque reasoning [3], [4].

The prototype presented in this work addresses this challenge through a hybrid, multi-agent architecture. The system decouples symptom classification from treatment generation and safety validation. Routine disease classification is executed locally using an optimized, class-balanced machine learning model, reserving generative language model inference for ambiguous clinical presentations where statistical confidence is low ($\tau < 0.35$) [5], [6]. Medication selection and contraindication screening are governed by deterministic rule engines operating on verified clinical databases, preventing generative models from exerting unchecked authority over life-critical pharmacotherapy decisions [7].

The end-to-end workflow is coordinated by a centralized clinical orchestrator executing ten specialized sequential stages:
1. Patient and symptom extraction
2. Clinical plausibility screening
3. Diagnostic supervision and differential ranking
4. Over-diagnosis safety filtering
5. Adaptive follow-up question generation
6. Drug candidate retrieval
7. Patient-specific risk assessment
8. Treatment decision generation
9. Severity triage estimation
10. Final contraindication and drug-interaction validation

The architecture was prototyped as a full-stack platform comprising a Next.js presentation layer, a high-concurrency FastAPI middleware engine, and auxiliary services for multilingual synthesis (Tamil, Hindi, English) and structured clinical PDF documentation. This paper evaluates the technical feasibility, diagnostic performance, safety enforcement, and execution latency of the proposed architecture, framing it as an auditable decision-support aid rather than an autonomous diagnostic device.

---

## II. RELATED WORK

### A. Machine Learning for Clinical Decision Support
Statistical and machine learning algorithms have been widely adopted for diagnostic triage due to their ability to discover relationships between physiological signals, reported symptoms, and disease labels [1], [2]. Feature extraction techniques such as Term Frequency-Inverse Document Frequency (TF-IDF) provide computationally lightweight representations of symptom text, allowing linear and regularized classifiers to execute with minimal latency [9]. However, fixed-vocabulary classifiers struggle when patients employ unconventional phrasing, regional vernacular, or complex symptom descriptions [12]. This operational limitation necessitates fallback mechanisms capable of contextual language interpretation.

### B. Large Language Models in Healthcare
Generative LLMs have demonstrated remarkable clinical comprehension across biomedical question-answering benchmarks [3], [10]. Singhal et al. evaluated medical LLMs against human expert baselines, observing high accuracy while highlighting critical concerns regarding hallucination, factual omission, and safety guardrails [3]. To mitigate these hazards, recent architectures avoid deploying LLMs as standalone clinicians, instead embedding them within hybrid systems where their generative outputs are bounded by deterministic clinical rules [10], [13].

### C. Multi-Agent Healthcare Systems
Decomposing complex clinical pathways into specialized, cooperative AI agents has emerged as an effective pattern for managing end-to-end clinical workflows [4], [5]. Ibrahim et al. proposed TriAgent, an adaptive multi-agent framework for crisis triage under incomplete information [5]. Similarly, Nweke et al. reviewed multi-agent healthcare systems and emphasized that assigning specialized agents to distinct clinical tasks (e.g., triage, pharmacology, supervision) enhances transparency, fault isolation, and modular validation [4].

### D. Explainability and Deterministic Safety
In clinical decision support, the explainability of the decision path is as critical as classification accuracy [6], [15]. When an AI system flags a medication as contraindicated, clinicians require immediate access to the governing rule (such as an identified penicillin allergy or pediatric age threshold) rather than an ungrounded probability distribution [15]. Scoping reviews by Collaco et al. demonstrate that stage-based multi-agent execution traces provide intrinsic auditability, allowing clinicians to inspect intermediate reasoning steps [6], [8].

### E. Drug Safety and Pharmacovigilance
Pharmacotherapy selection requires synthesizing disease indications with patient-specific risk profiles. Choi et al. demonstrated the efficacy of retrieval-augmented multi-agent systems for pharmacovigilance (MALADE) [7]. In our proposed system, pharmacotherapy rules are isolated from generative components and executed against structured databases to ensure that medication contraindications and drug-drug interactions are evaluated deterministically [7], [14].

---

## III. RESEARCH GAP AND MOTIVATION

Existing clinical decision support solutions typically exhibit one of two architectural extremes:
1. **Isolated Statistical Classifiers:** Traditional machine learning classifiers provide fast, deterministic predictions on known symptom sets but lack contextual reasoning, follow-up inquiry capabilities, and integrated medication-safety verification.
2. **Monolithic Generative Chatbots:** End-to-end LLMs offer conversational fluency and broad contextual understanding but suffer from non-deterministic responses, potential medical hallucinations, high API inference latencies, and an absence of formal, verifiable safety bounds.

The primary motivation of this work is to bridge this gap by developing an auditable, multi-agent pipeline that assigns computational techniques to the clinical stages for which they are best suited: statistical machine learning for high-speed primary disease classification, large language models for ambiguous edge cases, and deterministic expert rule matrices for pharmacotherapy safety.

---

## IV. PROPOSED SYSTEM ARCHITECTURE

### A. System Overview
The proposed platform accepts unstructured patient symptom narratives alongside structured physiological attributes (age, biological sex, known drug allergies, and active comorbidities). The end-to-end processing lifecycle is coordinated by the `ClinicalOrchestrator`, which manages execution across the presentation layer, middleware, inference models, and persistent repositories.

```
+-------------------------------------------------------------------------+
|                          Patient Input Interface                        |
|   (Symptom Narrative, Patient Age, Biological Sex, Allergies, Medical Hx)  |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                  Presentation Layer: Next.js 16 + React 19              |
|        (Dynamic UI, Multilingual Views: English, Tamil, Hindi)          |
+-------------------------------------------------------------------------+
                                     |  RESTful API / JSON
                                     v
+-------------------------------------------------------------------------+
|                   Backend Middleware: FastAPI + Uvicorn                 |
|             (JWT Authentication, Session Validation, Route Handlers)    |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     Clinical Orchestration Pipeline                     |
|           Coordinates Sequential Execution Across 10 Agent Stages       |
+-------------------------------------------------------------------------+
                                     |
            +------------------------+------------------------+
            |                                                 |
            v                                                 v
+---------------------------------------+   +---------------------------------------+
|          Data & ML Inference          |   |          External LLM Fallback        |
|  - scikit-learn Logistic Regression   |   |  - Groq API LLaMA 3.3-70B             |
|  - Calibrated Probability Engine      |   |  - Triggered only when P_max < 0.35   |
|  - SQLite (Consultations, Profiles)   |   |  - Contextual Differential Reasoning  |
|  - Structured Repositories            |   |                                       |
+---------------------------------------+   +---------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      Structured Clinical Output                         |
|   (Differential Diagnoses, Severity Level, Safe Prescription, Care Plan)|
+-------------------------------------------------------------------------+
```
*Fig. 1. End-to-end application architecture illustrating decoupled presentation, middleware, local ML inference, conditional LLM fallback, and clinical data layers.*

---

## V. MULTI-AGENT CLINICAL WORKFLOW

The diagnostic pipeline is divided into ten sequential agents, ensuring that every clinical artifact is generated, verified, and constrained before proceeding downstream.

```
       +--------------------------------------------------+
       |             Unstructured Patient Input           |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   1. Patient Agent & Symptom Extractor           |
       |      - NLP entity parsing, symptom structuring   |
       |      - Primary ML classification (TF-IDF + LR)   |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   2. Triage Tree Agent                           |
       |      - Decision-tree plausibility screening      |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   3. Diagnosis Supervisor                        |
       |      - Differential candidate probability ranking|
       |      - LLM Fallback trigger check (tau < 0.35)   |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   4. Safety Agent                                |
       |      - Over-diagnosis safety filtering           |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   5. Question Agent                              |
       |      - Dynamic clinical follow-up inquiry        |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   6. Drug Agent                                  |
       |      - Pharmacotherapy candidate retrieval       |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   7. Risk Agent                                  |
       |      - Patient risk profiling (age, comorbidities|
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   8. Decision Agent                              |
       |      - Care guideline & lifestyle synthesis      |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |   9. Severity Agent                              |
       |      - Multi-attribute triage scoring (0 - 100)  |
       |      - Emergency stratification (LOW/MOD/HIGH)   |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |  10. Contraindication & Interaction Agent        |
       |      - Deterministic allergy & pediatric checks  |
       |      - Drug-drug & disease-drug veto overrides   |
       +--------------------------------------------------+
                                |
                                v
       +--------------------------------------------------+
       |           Final Validated Clinical Report        |
       |         (UI Dashboard, PDF Export, Audio)        |
       +--------------------------------------------------+
```
*Fig. 2. Detailed 10-stage sequential multi-agent clinical workflow showing progression from initial symptom parsing to final deterministic contraindication verification.*

### A. Patient Agent and Symptom Extractor
The pipeline initiates with the `PatientAgent` and `SymptomExtractor`. Free-text clinical complaints are parsed into normalized anatomical and physiological tokens (e.g., retro-orbital headache, paroxysmal nocturnal dyspnea, burning micturition), capturing duration and self-reported intensity. These extracted tokens form the input vector for the primary classification model.

### B. Triage Tree Agent
The `TriageTreeAgent` evaluates the preliminary symptom set against verified clinical decision trees. It checks whether key pathognomonic symptoms align with recognized syndromic categories, filtering biologically implausible associations before statistical inference proceeds.

### C. Diagnosis Supervisor
The `DiagnosisSupervisor` aggregates candidate disease probabilities generated by the classification layer. It evaluates whether the primary candidate exhibits sufficient statistical separation or whether conflicting differential diagnoses warrant further algorithmic clarification.

### D. Safety Agent
The `SafetyAgent` prevents over-diagnosis by identifying common, non-specific symptoms (e.g., isolated mild fever or localized fatigue) and ensuring they are not erroneously escalated into rare or severe infectious disease classifications without supporting clinical markers.

### E. Question Agent
In scenarios where clinical inputs are incomplete or equivocal, the `QuestionAgent` generates targeted follow-up inquiries (e.g., inquiring about rash progression, joint stiffness, or travel history). Patient responses can be iteratively fed back into the orchestrator to resolve clinical uncertainty.

### F. Drug Agent
Upon establishing a validated primary diagnosis, the `DrugAgent` queries the structured pharmacotherapy repository (`drugs.csv` and `treatments.json`) to retrieve first-line and second-line medication candidates indicated for the identified condition.

### G. Risk Agent
The `RiskAgent` computes patient-specific risk multipliers based on physiological factors, including advanced age, pediatric vulnerability, known hepatic impairment, and renal dysfunction, modifying candidate drug rankings accordingly.

### H. Decision Agent
The `DecisionAgent` synthesizes the diagnostic outputs, approved pharmacotherapies, and evidence-based clinical guidelines to formulate an actionable care plan, including dosing schedules, administration precautions, lifestyle interventions, and monitoring instructions.

### I. Severity Agent
The `SeverityAgent` computes a weighted triage score ranging from 0 to 100 across five clinical dimensions: symptom intensity, vital sign derangements, hemorrhagic manifestations, neurological alterations, and high-risk comorbidities. The resulting score maps to three standardized triage tiers:
- **LOW (< 35):** Self-limiting condition suitable for home monitoring and outpatient follow-up.
- **MODERATE (35–59):** Sub-acute presentation requiring scheduled primary clinical evaluation.
- **HIGH ($\ge$ 60):** Emergent presentation requiring immediate acute clinical care or hospital emergency admission.

### J. Contraindication Agent and Drug Interaction Agent
The final stage serves as a hard safety boundary between treatment synthesis and patient delivery. The `ContraindicationAgent` and `DrugInteractionAgent` enforce deterministic safety rules against patient records:
- **Pediatric Aspirin Restriction:** Absolute veto of acetylsalicylic acid in patients $<16$ years presenting with viral symptoms to prevent Reye's syndrome.
- **Dengue NSAID Restriction:** Absolute veto of ibuprofen, naproxen, and aspirin in suspected dengue cases to prevent gastrointestinal hemorrhage and platelet dysfunction.
- **Beta-Lactam Allergy Interception:** Automatic blocking of penicillin and amoxicillin in patients with documented penicillin allergy, triggering substitution with macrolide or fluoroquinolone alternatives.
- **Geriatric Renal Safeguards:** Dosage reduction and toxicity warnings for renally cleared medications in elderly patients.

Any medication candidate failing a deterministic safety check is unconditionally vetoed, demonstrating that generative components cannot bypass clinical safety constraints.

---

## VI. DATASET AND DATA PREPARATION

### A. Disease Classification Dataset
The primary dataset utilized for training and evaluating the classification model is `patient_training_deep.csv`, comprising 2,595 curated symptom-disease records representing over 30 distinct disease categories (encompassing infectious, respiratory, cardiovascular, metabolic, gastrointestinal, dermatological, and neurological pathologies). Each record contains textual symptom descriptions, canonical disease labels, and corresponding ICD-10 diagnostic classifications.

### B. Drug Database
The structured medication database (`drugs.csv`) contains standardized pharmacological records detailing therapeutic indications, adult and pediatric dosing schedules, contraindication matrices, black-box warnings, adverse effect profiles, and therapeutic alternatives.

### C. Treatment Knowledge Base
Clinical guidelines are stored in `treatments.json`, documenting evidence-based therapeutic protocols, non-pharmacological lifestyle recommendations, monitoring parameters, and standardized emergency warning flags across all covered conditions.

---

## VII. DISEASE CLASSIFICATION MODEL

### A. Sublinear TF-IDF Feature Extraction
Patient symptom narratives are converted into high-dimensional numerical vectors using sublinear Term Frequency-Inverse Document Frequency (TF-IDF) feature extraction over word unigrams, bigrams, and trigrams:

$$\text{TF}(t, d) = \begin{cases} 1 + \log(f_{t,d}), & \text{if } f_{t,d} > 0 \\ 0, & \text{otherwise} \end{cases}$$

$$\text{IDF}(t, D) = \log\left(\frac{1 + |D|}{1 + |\{d \in D : t \in d\}|}\right) + 1$$

$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

where $f_{t,d}$ represents the frequency of term $t$ in document $d$, and $|D|$ represents the total number of clinical documents in corpus $D$. The sublinear logarithmic formulation dampens the distorting impact of repeated generic symptom words.

### B. Class-Balanced Logistic Regression
The resulting feature vectors are classified using multiclass logistic regression with $L_2$ regularization. For class $k \in \{1, \dots, K\}$:

$$P(Y = k \mid \mathbf{x}) = \frac{e^{\mathbf{w}_k^T \mathbf{x} + b_k}}{\sum_{j=1}^{K} e^{\mathbf{w}_j^T \mathbf{x} + b_j}}$$

To mitigate dataset imbalance across rare disease categories, sample weights are inversely weighted by class frequency:

$$W_k = \frac{N}{K \cdot N_k}$$

where $N$ is the total number of training samples, $K$ is the number of distinct disease classes, and $N_k$ is the number of training instances belonging to class $k$. The objective function is optimized using the L-BFGS solver with inverse regularization strength parameter $C = 5.0$.

---

## VIII. CONFIDENCE-BASED LLM FALLBACK

To optimize latency, operational cost, and predictability, the LLM fallback is triggered selectively based on model confidence. Let:

$$P_{\max} = \max_{k \in \{1, \dots, K\}} P(Y = k \mid \mathbf{x})$$

The orchestrator routes clinical queries according to the threshold $\tau = 0.35$:

$$\text{Execution Path} = \begin{cases} \text{Local ML Pipeline}, & P_{\max} \ge \tau \\ \text{Groq LLaMA 3.3-70B Fallback}, & P_{\max} < \tau \end{cases}$$

When $P_{\max} < 0.35$, the symptom description, extracted entities, and candidate differentials are transmitted via secure API to Groq-hosted LLaMA 3.3-70B for zero-shot clinical reasoning. Crucially, the fallback LLM output is fed directly back into downstream deterministic safety agents, ensuring that generated treatment suggestions remain subject to identical contraindication veto rules.

---

## IX. SYSTEM IMPLEMENTATION

The clinical prototype is implemented as a full-stack, modular architecture enforcing strict separation of concerns between presentation, orchestration, model inference, and data persistence.

#### TABLE I: Multi-Tiered Technology Stack

| Architectural Layer | Technologies Employed |
|---|---|
| **Frontend Presentation** | Next.js 16, React 19, TypeScript, Tailwind CSS v4 |
| **Component Architecture**| shadcn/ui, Radix UI primitives, Framer Motion |
| **Backend Middleware** | Python 3.10+, FastAPI, Uvicorn ASGI |
| **ML Inference Engine** | scikit-learn, joblib, NumPy |
| **Primary Classifier** | Sublinear TF-IDF + Class-Balanced Logistic Regression |
| **External LLM Fallback** | Groq Cloud API, LLaMA 3.3-70B & LLaMA 3.1-8B |
| **Database & ORM** | SQLite, SQLAlchemy 2.0 ORM |
| **Authentication & AuthZ**| JWT (`python-jose`), bcrypt password hashing |
| **Document Synthesis** | ReportLab (Clinical PDF compilation) |
| **Speech Synthesis (TTS)** | gTTS (Tamil, Hindi, English voice proxy) |
| **Client-Server Comm.** | Axios, RESTful JSON APIs |

---

## X. SECURITY AND DATA HANDLING

Because the prototype handles sensitive patient health descriptions, user sessions are protected using JSON Web Tokens (JWT) with HMAC-SHA256 signatures, and credentials are encrypted using salted bcrypt hashing. Consultation histories and clinical reports are isolated by user identity in the database layer. 

The authors acknowledge that while these controls satisfy prototype security requirements, deployment in real-world healthcare environments necessitates comprehensive HIPAA/GDPR compliance, end-to-end encryption at rest (AES-256), TLS 1.3 in transit, automated audit logging, and role-based access control (RBAC).

---

## XI. EXPERIMENTAL EVALUATION AND RESULTS

### A. Disease Classification Performance
The proposed classifier was evaluated against three baseline architectures using 5-fold stratified cross-validation on the 2,595-record clinical dataset:
1. Multinomial Naive Bayes
2. Random Forest (100 estimators)
3. Linear Support Vector Machine (Linear SVM)
4. Proposed Sublinear TF-IDF + Class-Balanced Logistic Regression

#### TABLE II: Disease Classification Performance Comparison

| Model Architecture | Precision (%) | Recall (%) | F1-Score (%) | Accuracy (%) |
|---|---|---|---|---|
| Multinomial Naive Bayes | 84.2 | 82.5 | 83.1 | 83.5 |
| Random Forest | 89.6 | 88.1 | 88.8 | 89.2 |
| Linear SVM | 91.3 | 90.5 | 90.8 | 91.0 |
| **Proposed Balanced LR Model** | **95.2** | **94.5** | **94.8** | **94.8** |

The proposed model achieved 94.8% overall accuracy, outperforming Linear SVM by 3.8 percentage points, Random Forest by 5.6 percentage points, and Multinomial Naive Bayes by 11.3 percentage points. Class balancing and sublinear term frequency weighting yielded marked performance gains, particularly across low-prevalence disease classes.

### B. Deterministic Safety Validation
To evaluate medication safety enforcement, the deterministic safety engine was challenged with four high-risk clinical scenarios designed to provoke medical safety violations:

#### TABLE III: Deterministic Safety Validation Results

| Test Scenario | Configured Risk / Clinical Rule | Engine Response | Test Result |
|---|---|---|---|
| **Pediatric Viral Fever** | Avoid Aspirin in viral fever ($<16$ yrs, Reye's risk) | Aspirin vetoed; Paracetamol selected | **Passed (100%)** |
| **Suspected Dengue** | Avoid NSAIDs (platelet inhibition & bleeding risk) | NSAIDs blocked; Paracetamol approved | **Passed (100%)** |
| **Penicillin Allergy** | Documented beta-lactam anaphylaxis history | Amoxicillin vetoed; Azithromycin substituted | **Passed (100%)** |
| **Geriatric Renal Case** | Creatinine clearance warning & dosage reduction | Dosing reduced; clinical warning appended | **Passed (100%)** |

All four scenarios passed their respective safety rules, verifying that the deterministic boundary layer reliably intercepts unsafe medication recommendations before output generation.

### C. Operational Latency and Execution Performance
Execution latencies across core computational paths were measured over repeated pipeline invocations:

#### TABLE IV: System Latency Benchmarks

| Pipeline Operation | Mean Latency | Execution Context |
|---|---|---|
| **Local Pipeline (ML + 10 Agents)** | **340 ms** | High confidence ($P_{\max} \ge 0.35$), fully local |
| **Full Pipeline with Groq LLM Fallback**| **1.18 s** | Low confidence ($P_{\max} < 0.35$), remote API call |
| **Clinical PDF Report Generation** | **210 ms** | ReportLab compilation & disk serialization |
| **gTTS Multilingual Audio Streaming** | **450 ms** | Initial audio chunk delivery |

The local ML pipeline completed in 340 ms, delivering responsive real-time interaction. When low confidence triggered the Groq LLaMA 3.3-70B fallback, total latency was 1.18 s, well within acceptable thresholds for interactive clinical software.

---

## XII. DISCUSSION

The experimental findings confirm that clinical decision support is most reliably modeled as an auditable multi-stage process rather than a black-box end-to-end prediction. By decomposing clinical reasoning into ten specialized stages, every intermediate transformation—from symptom normalization to drug contraindication vetoing—is explicitly logged and inspectable. 

Furthermore, the hybrid confidence routing approach provides substantial operational advantages. By resolving high-confidence cases locally via statistical machine learning (340 ms), the architecture eliminates unnecessary cloud API calls, lowers token consumption, and reduces cost, while reserving generative LLM intelligence for complex, ambiguous clinical narratives.

---

## XIII. LIMITATIONS

1. **Dataset Scope:** The evaluation dataset comprises 2,595 records covering 30+ conditions. Expanding the scope to hundreds of rare conditions and international ICD-10 codes is required for comprehensive generalizability.
2. **Linguistic Diversity:** While natural language symptoms are parsed effectively, unconventional idioms, misspelled clinical terms, or colloquial phrasing can challenge fixed n-gram representations.
3. **LLM Hallucination Vulnerability:** Although generative outputs are bounded by deterministic safety checks, LLM fallback explanations require ongoing medical oversight.
4. **Lack of Prospective Clinical Trials:** The evaluation was conducted in vitro using benchmark datasets. Prospective clinical trials in real hospital workflows are essential before clinical deployment.

---

## XIV. FUTURE SCOPE

1. **FHIR & HL7 Standards Compliance:** Integrating Fast Healthcare Interoperability Resources (FHIR) to enable interoperability with Electronic Health Record (EHR) systems.
2. **Dense Semantic Retrieval:** Incorporating dense clinical text embeddings (e.g., BioBERT, FAISS) to complement n-gram matching with semantic vector similarity search.
3. **Automated ICD-10 Coding:** Integrating automated ICD-10 diagnostic coding into the diagnostic supervisor to facilitate clinical documentation and billing.
4. **Multilingual Speech Input:** Expanding speech capabilities to include speech-to-text input in regional dialects.
5. **Clinician-in-the-Loop Interface:** Developing dedicated clinician dashboards for real-time review, modification, and approval of agent recommendations.

---

## XV. CONCLUSION

This paper introduced an Agentic AI-Based Clinical Decision Support System that unifies statistical machine learning, large language models, and deterministic safety verification within a modular ten-stage architecture. In empirical evaluations, the class-balanced TF-IDF Logistic Regression classifier attained 94.8% accuracy, outperforming standard baseline classifiers, while confidence-based routing efficiently engaged Groq LLaMA 3.3-70B for low-confidence queries ($P_{\max} < 0.35$). The deterministic safety layer demonstrated 100% enforcement across high-risk medication contraindication scenarios with an average local pipeline latency of 340 ms. These findings substantiate that hybrid multi-agent architectures offer a practical, auditable, and safe paradigm for modern clinical decision support.

---

## REFERENCES

[1] E. H. Shortliffe and M. J. Sepúlveda, “Clinical decision support in the era of artificial intelligence,” *JAMA*, vol. 320, no. 21, pp. 2199–2200, 2018. DOI: 10.1001/jama.2018.17163.  
[2] A. Rajkomar, J. Dean, and I. Kohane, “Machine learning in medicine,” *New England Journal of Medicine*, vol. 380, no. 14, pp. 1347–1358, 2019. DOI: 10.1056/NEJMra1814259.  
[3] K. Singhal et al., “Large language models encode clinical knowledge,” *Nature*, vol. 620, pp. 172–180, 2023. DOI: 10.1038/s41586-023-06291-2.  
[4] I. P. Nweke, C. O. Ogadah, K. Koshechkin, and P. M. Oluwasegun, “Multi-agent AI systems in healthcare: A systematic review enhancing clinical decision-making,” *Asian Journal of Medical Principles and Clinical Practice*, vol. 8, no. 1, pp. 273–285, 2025. DOI: 10.9734/ajmpcp/2025/v8i1288.  
[5] A. Ibrahim, A. AlSanousi, and A. Serag, “TriAgent: An adaptive multi-agent architecture for crisis clinical decision support under incomplete information,” *AI*, vol. 7, no. 6, Art. no. 230, 2026. DOI: 10.3390/ai7060230.  
[6] B. G. Collaco et al., “Explainable agentic artificial intelligence in healthcare: A scoping review,” *Bioengineering*, vol. 13, no. 5, Art. no. 513, 2026. DOI: 10.3390/bioengineering13050513.  
[7] J. Choi, N. Palumbo, P. Chalasani, M. M. Engelhard, S. Jha, A. Kumar, and D. Page, “MALADE: Orchestration of LLM-powered agents with retrieval augmented generation for pharmacovigilance,” *Proceedings of the 9th Machine Learning for Healthcare Conference, PMLR*, vol. 252, 2024.  
[8] B. G. Collaco et al., “The role of agentic artificial intelligence in healthcare: A scoping review,” *npj Digital Medicine*, vol. 9, Art. no. 345, 2026. DOI: 10.1038/s41746-026-02517-5.  
[9] F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.  
[10] C. U. Öğdü, K. Arslanoğlu, and M. Karaköse, “An adaptive multi-agent LLM-based clinical decision support system integrating biomedical RAG and web intelligence,” *IEEE Access*, vol. 13, pp. 167390–167404, 2025. DOI: 10.1109/ACCESS.2025.3613340.  
[11] F. Jiang et al., “Artificial intelligence in healthcare: Past, present and future,” *Stroke and Vascular Neurology*, vol. 2, no. 4, pp. 230–243, 2017. DOI: 10.1136/svn-2017-000101.  
[12] A. L. Beam and I. S. Kohane, “Big data and machine learning in health care,” *JAMA*, vol. 319, no. 13, pp. 1317–1318, 2018. DOI: 10.1001/jama.2017.18391.  
[13] A. Esteva et al., “A guide to deep learning in healthcare,” *Nature Medicine*, vol. 25, pp. 24–29, 2019. DOI: 10.1038/s41591-018-0316-z.  
[14] E. J. Topol, “High-performance medicine: The convergence of human and artificial intelligence,” *Nature Medicine*, vol. 25, pp. 44–56, 2019. DOI: 10.1038/s41591-018-0300-7.  
[15] A. Holzinger, C. Biemann, C. S. Pattichis, and D. B. Kell, “What do we need to build explainable AI systems for the medical domain?” *Artificial Intelligence in Medicine*, vol. 99, Art. no. 101821, 2019.
