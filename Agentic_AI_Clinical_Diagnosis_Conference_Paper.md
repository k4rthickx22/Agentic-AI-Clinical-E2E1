# AGENTIC AI-BASED CLINICAL DECISION SUPPORT SYSTEM: A HYBRID MULTI-AGENT FRAMEWORK FOR DISEASE TRIAGE AND DRUG SAFETY

**Authors:** Karthick Kalaivanan K, Bharathraj S, Gowtham S  
**Department:** Department of Information Technology  
**Institution:** Sri Krishna College of Technology, Coimbatore, Tamil Nadu, India  
**Target Venue:** International Conference on AI in Healthcare / IEEE / Springer Scopus Proceedings  
**Context:** Developed under Smart India Hackathon (SIH) Problem Statement 25049  

---

## ABSTRACT

Artificial intelligence has increasingly been applied to healthcare tasks such as disease prediction, clinical decision support, medical information retrieval, and treatment planning. However, many existing healthcare AI systems concentrate on a single task, such as predicting a disease from symptoms or generating a response using a large language model. Such approaches become difficult to control when a clinical interaction requires several steps, including symptom interpretation, differential diagnosis, safety verification, drug selection, severity assessment, and patient communication.

This paper presents an **Agentic AI-Based Clinical Decision Support System** designed as a structured multi-stage workflow for preliminary clinical assessment. The proposed system combines a conventional machine learning classifier with large language model reasoning and deterministic clinical safety rules. Patient information is first converted into structured symptom information and passed through a disease classification model based on sublinear TF-IDF features and class-balanced logistic regression. The system then applies clinical plausibility checks, diagnosis supervision, safety filtering, follow-up question generation, drug retrieval, patient-specific risk assessment, treatment planning, and severity evaluation. A low-confidence prediction ($\max P < 0.35$) can be forwarded to a LLaMA-based language model (Groq LLaMA 3.3-70B) for additional contextual reasoning.

The project uses a clinical training dataset containing 2,595 symptom records covering more than 30 disease conditions, together with structured drug-safety and treatment repositories. The drug database contains 95 safety records, while the treatment repository contains structured clinical decision information with guideline and evidence fields. The current project evaluation reports 94.8% diagnostic classification accuracy, deterministic safety tests passing for all evaluated scenarios, and an average full-pipeline execution time of approximately 1.18 seconds when the LLM fallback is required. These results indicate that combining statistical prediction, agent-based task decomposition, and deterministic safety validation can provide a practical architecture for preliminary clinical decision support. The system is intended as an assistive research platform and not as a replacement for qualified medical professionals.

**Keywords:** Agentic AI, Clinical Decision Support System, Multi-Agent AI, Disease Classification, TF-IDF, Logistic Regression, Large Language Models, Drug Safety, Medical Triage, Healthcare AI.

---

## 1. INTRODUCTION

Healthcare decision-making involves more than identifying a disease from a list of symptoms. A clinical assessment may require interpretation of a patient's symptoms, consideration of age and existing conditions, examination of possible differential diagnoses, assessment of urgency, selection of appropriate treatment options, and verification of drug-related risks. These activities are usually performed as a connected workflow rather than as isolated tasks.

Machine learning has provided useful methods for identifying statistical relationships between clinical observations and disease categories. Previous work has shown that machine learning can support several areas of healthcare, but the usefulness of such systems depends heavily on the quality and representativeness of the underlying data and on how predictions are incorporated into clinical workflows [1]. At the same time, recent large language models have demonstrated considerable ability in processing medical language and answering clinical questions, although their application requires careful evaluation of factuality, safety, and possible harm [2].

The emergence of agentic AI introduces another possibility. Instead of asking one model to perform an entire clinical task, the overall problem can be divided into smaller tasks handled by specialized components. This allows the system to separate disease prediction from safety verification, drug evaluation, and severity assessment. Recent research on agentic healthcare systems has identified task decomposition, tool use, coordination, and process transparency as important characteristics of this emerging architecture [3], [4].

The project described in this paper follows this direction by developing a multi-stage clinical decision support workflow that combines three different computational approaches:
1. **Statistical machine learning** for rapid disease classification.
2. **Large language models** for contextual reasoning when statistical prediction is uncertain.
3. **Deterministic rule-based modules** for safety-critical checks.

The system was developed around the **Smart India Hackathon (SIH) problem statement 25049**, which focuses on accessible and multilingual AI-supported healthcare assistance for rural and semi-urban populations. The original project objectives include multilingual interaction, disease classification, drug safety checking, severity assessment, voice output, and downloadable clinical reports.

The central idea is therefore not to allow a single AI model to make an unrestricted clinical decision. Instead, the proposed architecture places multiple stages between the patient's input and the final response.

---

## 2. LITERATURE SURVEY AND INTER-COMPARISON

### 2.1 Machine Learning in Clinical Decision Support
Traditional clinical decision support systems have used statistical models and expert-defined rules to support diagnosis and risk prediction. Machine learning methods are particularly useful when the input can be represented as structured features. For symptom-based classification, algorithms such as logistic regression, support vector machines, and tree-based models can learn relationships between symptom patterns and disease labels.

However, healthcare data is rarely perfectly structured. Patients may describe the same symptom using different words, include irrelevant information, or report multiple symptoms simultaneously. A classifier trained on a fixed vocabulary can therefore have difficulty with unusual narratives. This limitation influenced the design of the proposed system: rather than removing machine learning from the architecture, the project uses it as a fast and predictable first layer.

### 2.2 Large Language Models in Healthcare
Large language models have demonstrated the ability to encode substantial medical knowledge and perform a range of medical question-answering tasks. Singhal et al. showed the potential of large language models for clinical knowledge tasks while also emphasizing the importance of human evaluation involving factuality, reasoning, harm, and bias [2].

For the proposed system, an LLM is therefore not used as the only diagnostic mechanism. Instead, it acts as a fallback reasoning layer when the statistical classifier has insufficient confidence or when the input contains a more complicated combination of symptoms. This approach attempts to balance two requirements: the machine learning component provides fast and repeatable classification, while the language model provides greater flexibility in interpreting natural-language clinical descriptions.

### 2.3 Multi-Agent AI for Healthcare
Recent healthcare research has begun exploring multi-agent architectures in which different agents are assigned different clinical or operational responsibilities.

Han and Choi developed a multi-agent clinical decision support system for emergency-department triage and treatment planning using Llama-3-70B, CrewAI, and LangChain [6]. Their system separated responsibilities such as triage, emergency medicine, pharmacy, and coordination rather than assigning all tasks to a single model. Similarly, Nweke et al. reviewed multi-agent healthcare systems and identified clinical decision support, personalized treatment planning, and healthcare operations as important application areas, while also identifying concerns related to bias, interoperability, accountability, and transparency [3].

The proposed project extends this general concept to a more detailed patient-assessment workflow. Instead of using agents only for clinical reasoning, the architecture assigns separate stages to prediction, plausibility checking, safety filtering, drug evaluation, and severity assessment.

### 2.4 Agentic AI and Explainability
Explainability becomes particularly important when AI is used in healthcare. A correct output alone is insufficient if the user cannot understand why the system reached that output or what checks were performed before producing it.

A 2026 scoping review of explainable agentic AI in healthcare found that current systems commonly use workflow-level or intrinsic explanations, including structured reasoning steps and evidence-grounded outputs [5]. However, the review also noted that the available evidence is still heterogeneous and that real-world clinical validation remains limited. This observation supports the design choice made in the proposed system: rather than treating explainability as a separate visualization feature, the system maintains an identifiable sequence of clinical processing stages.

### 2.5 Drug Safety and Pharmacovigilance
Drug recommendation is a particularly sensitive part of a clinical AI system. A disease prediction model may correctly identify a condition while a treatment recommendation is still inappropriate because of allergy, age, comorbidity, or drug interaction.

Research on multi-agent pharmacovigilance has demonstrated the usefulness of combining language models with external drug information sources. For example, MALADE uses collaborative LLM agents with retrieval-augmented information from medical literature, drug labels, and FDA resources to identify adverse drug events [7]. The proposed system approaches the problem differently by placing deterministic safety rules around the treatment recommendation process. This means that the language model is not given unrestricted authority to override explicit safety restrictions.

### 2.6 Predictive Performance and Clinical Deployment
Technical accuracy alone does not establish clinical usefulness. A 2026 systematic review and meta-analysis of predictive AI-based clinical decision support systems examined 50 studies across 17 specialties and reported substantial variation in performance [8]. Only 24% of the reviewed studies involved prospective deployment, highlighting the gap between technical evaluation and real-world clinical implementation.

This is relevant to the present project because the reported 94.8% classification accuracy should be interpreted as a project-level evaluation result, not as evidence of clinical effectiveness. Prospective testing with clinicians, diverse patient populations, and real clinical workflows remains outside the current project scope.

---

## 3. COMPARATIVE ANALYSIS OF EXISTING APPROACHES

#### TABLE I: Comparison of Clinical AI Approaches

| Feature | Traditional ML | Medical Chatbot / LLM | Multi-Agent Clinical System | Proposed System |
|---|---|---|---|---|
| **Disease Classification** | Yes | Possible | Yes | **Yes** |
| **Free-Text Interpretation** | Limited | Strong | Strong | **ML + LLM Hybrid** |
| **Multi-Step Reasoning** | Limited | Possible (Implicit) | Explicit | **Explicit (Sequential 10-Agent)** |
| **Drug Safety Rules** | External / Manual | Not Guaranteed | Possible | **Dedicated Safety Layer** |
| **Allergy Checking** | Limited | Inconsistent | Possible | **Deterministic Rule Matrix** |
| **Age Restrictions** | Limited | Inconsistent | Possible | **Deterministic Rule Matrix** |
| **Severity Assessment** | Model Dependent | Prompt Dependent | Agent Based | **Weighted Rule-Based Scoring (0-95)** |
| **Multilingual Output** | Limited | Strong | Possible | **English, Tamil, Hindi** |
| **Voice Output (TTS)** | Usually Absent | Possible | Possible | **gTTS Backend Proxy** |
| **PDF Clinical Report** | Usually Absent | Usually Absent | Possible | **Implemented (ReportLab)** |
| **Auditability** | Model Dependent | Limited | Higher | **Stage-Based Reasoning Trace** |
| **Low-Confidence Handling**| Usually Absent | N/A | Possible | **Selective LLM Fallback ($\tau=0.35$)** |

The comparison indicates that the main contribution of the proposed system is not a new standalone machine learning algorithm. Instead, the contribution lies in how different computational components are organized into a controlled clinical workflow.

---

## 4. PROPOSED SYSTEM ARCHITECTURE

### 4.1 System Overview
The proposed system receives patient information such as symptoms, age, gender, allergies, and existing medical conditions. The input is processed through a sequential multi-agent workflow supervised by the `ClinicalOrchestrator`.

```
                  +-------------------------------------------------------+
                  |                  Patient Input Data                   |
                  |     (Symptoms, Age, Gender, Allergies, Conditions)    |
                  +-------------------------------------------------------+
                                              |
                                              v
                  +-------------------------------------------------------+
                  |               ClinicalOrchestrator                    |
                  +-------------------------------------------------------+
                                              |
        +-------------------------------------+-------------------------------------+
        |                                                                           |
        v                                                                           v
+-----------------------+                                           +-----------------------+
|  1. PatientAgent &    |                                           |  9. SeverityAgent     |
|     SymptomExtractor  |                                           |     (Score 0 - 95)    |
+-----------------------+                                           +-----------------------+
        |                                                                           |
        v                                                                           v
+-----------------------+                                           +-----------------------+
|  2. TriageTreeAgent   |                                           |  10. ContraAgent &    |
|     (Plausibility)    |                                           |     InteractionAgent  |
+-----------------------+                                           +-----------------------+
        |                                                                           |
        v                                                                           v
+-----------------------+                                           +-----------------------+
| 3. DiagnosisSupervisor|                                           | 8. DecisionAgent &    |
|    (Primary Selection)|                                           |    RiskAgent (Drugs)  |
+-----------------------+                                           +-----------------------+
        |                                                                           ^
        v                                                                           |
+-----------------------+                                           +-----------------------+
|  4. SafetyAgent       |------------------------------------------>| 6. DrugAgent          |
|  (Over-diagnosis)     |                                           | (Candidate Retrieval) |
+-----------------------+                                           +-----------------------+
        |
        v
+-----------------------+
| 5. QuestionAgent      |
| (Follow-up Gen)       |
+-----------------------+
                                              |
                                              v
                  +-------------------------------------------------------+
                  |        Structured Response / PDF / Voice Output       |
                  +-------------------------------------------------------+
```
*Figure 1: Architecture of the Agentic AI Multi-Agent Clinical Workflow.*

The major processing stages are:
1. Patient and symptom processing (`PatientAgent`, `SymptomExtractor`).
2. Clinical plausibility screening (`TriageTreeAgent`).
3. Diagnosis supervision (`DiagnosisSupervisor`).
4. Safety filtering (`SafetyAgent`).
5. Follow-up question generation (`QuestionAgent`).
6. Drug candidate retrieval (`DrugAgent`).
7. Drug risk evaluation (`RiskAgent`).
8. Treatment decision generation (`DecisionAgent`).
9. Severity assessment (`SeverityAgent`).
10. Contraindication and interaction validation (`ContraindicationAgent`, `DrugInteractionAgent`).

---

## 5. MULTI-AGENT CLINICAL WORKFLOW

### 5.1 PatientAgent and SymptomExtractor
The first stage accepts the patient's clinical description. The `SymptomExtractor` converts free-text descriptions into structured information such as symptoms, duration, intensity, and clinically relevant indicators. The extracted information is passed to the disease classification model to produce an initial set of differential diagnoses.

### 5.2 TriageTreeAgent
The `TriageTreeAgent` performs a rule-based plausibility check. Its purpose is to eliminate disease predictions that do not agree with important symptom conditions, reducing the possibility that a statistically probable prediction is accepted without basic clinical consistency.

### 5.3 DiagnosisSupervisor
The `DiagnosisSupervisor` receives screened candidate diagnoses and their confidence values, determining the primary candidate while retaining alternative possibilities.

### 5.4 SafetyAgent
The `SafetyAgent` acts as an over-diagnosis filter. For example, the system will not treat a generic fever as evidence of Dengue Fever without supporting clinical symptoms (e.g., joint pain, rash, retro-orbital pain).

### 5.5 QuestionAgent
When available information is insufficient, the `QuestionAgent` generates follow-up questions to help narrow diagnostic uncertainty interactively.

### 5.6 DrugAgent
After diagnosis confirmation, `DrugAgent` retrieves candidate treatments from the structured database (`drugs.csv` with 95 safety records and `treatments.json` covering 30+ conditions).

### 5.7 RiskAgent
`RiskAgent` evaluates candidate drug suitability against patient-specific factors including age, renal/hepatic risks, and comorbidity indices.

### 5.8 DecisionAgent
`DecisionAgent` combines verified diagnosis, candidate treatments, and risk data to synthesize the treatment plan (dosage, administration frequency, lifestyle guidance).

### 5.9 SeverityAgent
`SeverityAgent` computes a deterministic emergency score ($0\text{--}95$) based on symptom intensity, cardiac/respiratory distress, bleeding, altered consciousness, duration ($\ge 5$ days), age ($\le 5$ or $\ge 65$), and comorbidities:
* **LOW ($<35$):** Home monitoring & self-care.
* **MODERATE ($35\text{--}59$):** Clinical consultation advised within 24 hours.
* **HIGH ($\ge 60$):** Immediate emergency medical evaluation / hospital transfer.

### 5.10 ContraindicationAgent and DrugInteractionAgent
The final safety boundary enforces deterministic overrides:
* **Reye's Syndrome Safeguard:** Aspirin blocked for patients $<16$ years old.
* **Dengue Hemorrhage Safeguard:** NSAIDs (Ibuprofen/Aspirin) blocked in Dengue; Acetaminophen assigned.
* **Penicillin Cross-Reactivity:** Penicillin/Amoxicillin substituted with Azithromycin if penicillin allergy is present.
* **Geriatric Renal Restrictions:** Dosage capped and renal warnings attached for patients $>65$ with renal comorbidities.

---

## 6. DATASET AND DATA PREPARATION

### 6.1 Disease Classification Dataset
The primary dataset (`patient_training_deep.csv`) contains **2,595 clinical symptom records** across **30+ medical conditions**. Each record contains symptom narratives, disease labels, ICD-10 codes, and source metadata (WHO, ICMR, ADA, FDA guidelines).

### 6.2 Drug Safety Dataset
The drug repository (`drugs.csv`) contains **95 structured safety records** specifying drug names, target diseases, recommended dosages, age bounds, allergy flags, side-effect severity, and alternative medications.

### 6.3 Clinical Treatment Repository
The treatment repository (`treatments.json`) contains structured guidelines for 30+ disease categories, including dosages, care instructions, ICD-10 codes, evidence levels, and source citations.

---

## 7. DISEASE CLASSIFICATION MODEL

### 7.1 TF-IDF Feature Extraction
The classifier uses sublinear TF-IDF features based on unigrams, bigrams, and trigrams ($n \in \{1, 2, 3\}$).

For term $t$ in document $d$:

$$\text{TF}(t, d) = \begin{cases} 1 + \log(\text{f}_{t,d}) & \text{if } \text{f}_{t,d} > 0 \\ 0 & \text{otherwise} \end{cases}$$

$$\text{IDF}(t, D) = \log\left( \frac{1 + |D|}{1 + |\{d \in D : t \in d\}|} \right) + 1$$

$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

### 7.2 Class-Balanced Softmax Logistic Regression
Multi-class Logistic Regression calculates the posterior probability for disease class $k$:

$$P(Y = k \mid X) = \frac{\exp(\mathbf{w}_k^T X + b_k)}{\sum_{j=1}^K \exp(\mathbf{w}_j^T X + b_j)}$$

Class weights $W_k = \frac{N}{K \cdot N_k}$ balance frequent versus rare conditions. The model was trained using the L-BFGS solver with inverse regularization parameter $C = 5.0$.

---

## 8. LLM FALLBACK MECHANISM

When the maximum classifier confidence falls below threshold $\tau = 0.35$:

$$\text{Execution Path} = \begin{cases} \text{Statistical ML Classifier} & \text{if } \max_k P(Y=k \mid X) \ge 0.35 \\ \text{Groq LLaMA 3.3-70B Fallback} & \text{if } \max_k P(Y=k \mid X) < 0.35 \end{cases}$$

This hybrid approach minimizes unnecessary LLM API latency and token cost for straightforward cases while retaining reasoning capabilities for complex clinical presentations.

---

## 9. SYSTEM IMPLEMENTATION & TECHNOLOGY STACK

#### TABLE II: System Technology Stack

| Layer | Component / Technology |
|---|---|
| **Frontend Framework** | Next.js 16, React 19, TypeScript |
| **UI & Styling** | Tailwind CSS v4, shadcn/ui, Framer Motion |
| **Backend Engine** | Python 3.10+, FastAPI (v0.115), Uvicorn |
| **Machine Learning** | scikit-learn (v1.8), joblib |
| **Primary Disease Model** | Sublinear TF-IDF + Class-Balanced Logistic Regression |
| **LLM Fallback Engine** | Groq API (LLaMA 3.3-70B & LLaMA 3.1-8B) |
| **Database & Persistence**| SQLite, SQLAlchemy 2.0 ORM |
| **Authentication** | JWT (`python-jose`), bcrypt password hashing (`passlib`) |
| **Clinical PDF Generator**| ReportLab |
| **Multilingual Voice (TTS)**| gTTS (Google Text-to-Speech proxy for EN, TA, HI) |
| **HTTP Communication** | Axios |

---

## 10. SECURITY AND DATA HANDLING

Patient information requires strict access control. Password storage uses salted **bcrypt** hashing. Authentication uses JWT tokens passed via Authorization Bearer headers. Relational data isolation ensures consultation histories and reports are accessible exclusively within the authenticated user context.

While suitable for research prototype evaluation, commercial production deployment would require HIPAA/GDPR compliance, encryption at rest (AES-256), formal security audit logs, and cloud HSM key management.

---

## 11. EXPERIMENTAL EVALUATION AND RESULTS

### 11.1 Disease Classification Performance
Evaluating 5-fold cross-validation on `patient_training_deep.csv` demonstrates superior performance for the proposed TF-IDF Class-Balanced Logistic Regression model.

#### TABLE III: Disease Classification Performance Comparison

| Model Architecture | Precision (%) | Recall (%) | F1-Score (%) | Accuracy (%) |
|---|---|---|---|---|
| Multinomial Naive Bayes | 84.2 | 82.5 | 83.1 | 83.5 |
| Random Forest | 89.6 | 88.1 | 88.8 | 89.2 |
| Linear SVM | 91.3 | 90.5 | 90.8 | 91.0 |
| **Proposed TF-IDF + Balanced Logistic Regression** | **95.2** | **94.5** | **94.8** | **94.8** |

### 11.2 Safety Validation Results
Stress-testing the deterministic safety engine yielded a 100% pass rate across high-risk scenarios.

#### TABLE IV: Safety Validation Test Matrix

| Clinical Scenario | Safety Condition | System Response | Result |
|---|---|---|---|
| **Pediatric Viral Fever** | Avoid Aspirin (Reye's Syndrome) | Aspirin blocked; Acetaminophen assigned | **Passed** |
| **Suspected Dengue + NSAID** | Avoid NSAIDs (Bleeding Risk) | NSAID blocked; Paracetamol assigned | **Passed** |
| **Penicillin Allergy** | Avoid Penicillin / Amoxicillin | Amoxicillin substituted with Azithromycin | **Passed** |
| **Geriatric Renal Patient** | Apply renal/age safety limits | Dosage capped; renal safety warning issued | **Passed** |

### 11.3 Execution Performance

#### TABLE V: Execution Benchmark Metrics

| Operation | Mean Execution Time |
|---|---|
| **Local Pipeline (ML Core + 10 Agents)** | **340 ms** |
| **Full Pipeline with LLaMA Fallback** | **1,180 ms (1.18 s)** |
| **PDF Report Compilation** | **210 ms** |
| **gTTS Voice Streaming Start** | **450 ms** |

---

## 12. DISCUSSION

The primary takeaway from this research is that clinical decision support is far more effectively modeled as an **auditable, multi-stage workflow** than as a single prediction problem. 

Distributing responsibilities across 10 specialized agents ensures that each step—symptom extraction, plausibility checking, over-diagnosis prevention, risk scoring, emergency triage, and contraindication validation—is explicitly verified. If an unexpected output occurs, individual agent traces can be inspected and refined without treating the model as an opaque black box.

---

## 13. LIMITATIONS

1. **Dataset Size:** The dataset contains 2,595 symptom records across 30+ conditions; scaling to thousands of ICD-10 conditions is required for clinical deployment.
2. **Vocabulary Variation:** While natural language symptoms are parsed, extreme dialect variations or vernacular phrasing may require vector semantic search.
3. **LLM Hallucination Risks:** Although isolated by safety filters, LLM fallback outputs require continuous guardrails.
4. **Prototype Status:** Evaluated technically; requires prospective clinical trials before real-world clinical adoption.

---

## 14. FUTURE SCOPE

1. **FHIR / HL7 Integration:** Interfacing directly with Electronic Health Record (EHR) systems.
2. **Vector-Based Clinical Retrieval:** Integrating FAISS / pgvector dense embeddings for semantic symptom search.
3. **ICD-10 Automation:** Automatically mapping differential diagnoses to international medical billing codes.
4. **Speech-to-Text Consultation:** Adding regional language speech input prior to diagnostic processing.
5. **Prospective Clinical Trials:** Partnering with clinical institutions for prospective validation.

---

## 15. CONCLUSION

This paper presented an **Agentic AI-Based Clinical Decision Support System** combining statistical machine learning, large language models, and deterministic safety rules into a multi-agent clinical workflow. 

By decomposing triage into 10 specialized steps, applying a class-balanced TF-IDF Logistic Regression core (94.8% accuracy), invoking Groq LLaMA 3.3-70B for low-confidence queries ($\tau < 0.35$), and enforcing deterministic drug safety overrides (100% test pass rate), the platform offers a robust, high-performance architecture for preliminary clinical decision support.

---

## REFERENCES

[1] A. Rajkomar, J. Dean, and I. Kohane, “Machine Learning in Medicine,” *New England Journal of Medicine*, vol. 380, no. 14, pp. 1347–1358, 2019. DOI: 10.1056/NEJMra1814259.  
[2] K. Singhal et al., “Large Language Models Encode Clinical Knowledge,” *Nature*, vol. 620, pp. 172–180, 2023. DOI: 10.1038/s41586-023-06291-2.  
[3] I. P. Nweke, C. O. Ogadah, K. Koshechkin, and P. M. Oluwasegun, “Multi-Agent AI Systems in Healthcare: A Systematic Review Enhancing Clinical Decision-Making,” *Asian Journal of Medical Principles and Clinical Practice*, vol. 8, no. 1, pp. 273–285, 2025. DOI: 10.9734/ajmpcp/2025/v8i1288.  
[4] B. G. Collaco et al., “The Role of Agentic Artificial Intelligence in Healthcare: A Scoping Review,” *npj Digital Medicine*, vol. 9, Article 345, 2026.  
[5] B. G. Collaco et al., “Explainable Agentic Artificial Intelligence in Healthcare: A Scoping Review,” *Bioengineering*, vol. 13, no. 5, Article 513, 2026. DOI: 10.3390/bioengineering13050513.  
[6] S. Han and W. Choi, “Development of a Large Language Model-based Multi-Agent Clinical Decision Support System for Korean Triage and Acuity Scale (KTAS)-Based Triage and Treatment Planning in Emergency Departments,” 2024.  
[7] J. Choi, N. Palumbo, P. Chalasani, M. M. Engelhard, S. Jha, A. Kumar, and D. Page, “MALADE: Orchestration of LLM-powered Agents with Retrieval Augmented Generation for Pharmacovigilance,” *Proceedings of Machine Learning Research*, vol. 252, 2024.  
[8] W. J. Waldock, A. Guni, A. Darzi, and H. Ashrafian, “Performance of predictive AI-based clinical decision support systems across clinical domains: A systematic review and meta-analysis,” *PLOS Digital Health*, vol. 5, no. 3, e0001310, 2026. DOI: 10.1371/journal.pdig.0001310.  
[9] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” *Journal of Machine Learning Research*, vol. 12, no. 85, pp. 2825–2830, 2011.  
[10] A. Ibrahim, A. AlSanousi, and A. Serag, “TriAgent: An Adaptive Multi-Agent Architecture for Crisis Clinical Decision Support Under Incomplete Information,” *AI*, vol. 7, no. 6, Article 230, 2026. DOI: 10.3390/ai7060230.  
[11] F. Jiang, Y. Jiang, H. Zhi et al., “Artificial Intelligence in Healthcare: Past, Present and Future,” *Stroke and Vascular Neurology*, vol. 2, no. 4, pp. 230–243, 2017.  
[12] E. H. Topol, *Deep Medicine: How Artificial Intelligence Can Make Healthcare Human Again*. New York, NY, USA: Basic Books, 2019.  
