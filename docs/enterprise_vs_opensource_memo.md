# Enterprise vs open-source agentic AI 

## Your open-source build (filled by Suha)

- Orchestrator: Our project, until week 11, uses an AgentPipeline that connects 5 sequential agaents: Data Verification, Preprocessing, Risk Scoring, Escalation.and Explanation/Audit. The Config.yaml file has the rules to control escalation. 
- LLM: We use a mock LLM to deliver plain language explanations of the agent's recommendations. It is important to know that the LLM is not used to make decisions or select the escalation route. The routing is determined by the Escalation agent.  
- UI: in week 11, our user interface is implemented as a Gradio Dashboard that gives clinicians the opportunity to review the information they have  about a patient and select to Approve, Modify, or Deny. they also get to add their notes and recommendations. these actions are recorded in a  JSON audit log without changing the original patient's records or placing orders. 
- Data: We mainly used synthetic patient data for model training and agent evaluation. We also succeeded to download the MIMIC-IV 3.1 data and load it into PostgreSQL, and created the derived sepsis-3 tables. So far, we used the MIMIC-IV data to extract a few samples to use in the teaching cases, but we have not evaluated the models on a full clinical cohort. 
- Where it runs (Colab / laptop): I run my implementation on a Windows 11 virtual machine that I access remotely through my laptop. The environment uses Python 3.9, VS Code, and PostgreSQL.


## Comparison table - Enterprise vs. Open-Source Comparison (filled by Suha)

| Comparison axis | Our open-source CDSS | Microsoft Copilot Studio / Azure AI Foundry | AWS Bedrock Agents | Google Vertex AI Agent Builder | OpenAI agent platforms |
|---|---|---|---|---|---|
| Student / prototype cost | No software license cost. We use Python and our existing local computing environment. | Licensing and cloud usage costs may apply. | Usage-based costs for models and supporting AWS services. | Usage-based costs for models and Google Cloud services. | API costs depend on the selected model and usage. |
| HIPAA / BAA available? | Not established for our teaching prototype. We have not implemented hospital-level security controls. | HIPAA coverage is available for eligible services under Microsoft's BAA [1]. | A BAA is available for eligible AWS services [2]. | A BAA is available for eligible Google Cloud services [3]. | A BAA is available for eligible OpenAI API services and configurations [4]. |
| Custom graph vs. vendor lock-in | We control our five-agent Python pipeline, risk models, and escalation rules in `config.yaml`. | Provides agent customization but introduces dependencies on Microsoft's services. | Supports customized agent tools and workflows within AWS. | Supports agent development using Google Cloud services. | Allows custom agent workflows through APIs, but depends on OpenAI services for model execution. |
| EHR / FHIR integration | Not implemented. Our MIMIC-IV data is stored in PostgreSQL. Bennett et al. (2023) demonstrated how similar data can be converted into FHIR resources, which could guide future integration [10]. | Azure Health Data Services supports FHIR, and FHIRlink can connect applications to FHIR servers [5, 11]. | AWS HealthLake supports FHIR data, but we would still need to connect and map our CDSS data [12]. | Cloud Healthcare API supports FHIR stores for exchanging clinical information [6]. | Would require developing and securing a connection to the hospital's EHR/FHIR API. |
| Audit / change control | Our system records agent decisions and clinician overrides in JSONL files. Git tracks code changes. | Provides enterprise monitoring and auditing tools. | AWS CloudTrail can record Bedrock API activity [7]. | Google Cloud provides audit logging for supported services. | Requires suitable application logging and organizational controls. |
| Accessibility for SAT5141 | Runs in our Windows 11 environment without requiring paid cloud services. | Requires Microsoft cloud access and configuration. | Requires AWS access, service configuration, and cost monitoring. | Requires Google Cloud access and configuration. | Requires API access, configuration, and usage monitoring. |

*Note: Having a BAA does not automatically make a CDSS HIPAA-compliant. The organization remains responsible for its implementation, security, clinical validation, and regulatory obligations.*



## ROI and integration parameters (filled by Suha)

| Parameter | Our open-source CDSS | Enterprise cloud platforms |
|---|---|---|
| License / seat cost (Year 1) | No software license cost for our current implementation, but development, computing resources, and maintenance require time. | Licensing, model usage, storage, and other services may add costs. Actual costs depend on the platform and usage. |
| LLM token budget for 10,000 explanations | Our mock LLM does not create API charges. Using a live LLM would introduce additional costs. | Would require estimating input and output tokens per explanation and calculating costs based on the selected model. |
| Engineer time to add a new tool | We would update the Python agents, configuration, and tests. We have direct control over these changes. | Existing connectors may reduce some development work, but setup, access permissions, and testing are still required. |
| BAA / HIPAA availability | Not established for our teaching prototype. Additional security and privacy controls would be required. | Eligible services may be covered by a BAA, but the hospital must still implement appropriate safeguards [1–4]. |
| EHR / FHIR write-back | Not implemented. Our system only records recommendations and clinician actions in local audit logs. | Could be developed through FHIR services and authorized APIs, but would require clinical validation, permissions, and safeguards [5, 6, 10–12]. |
| Other applications to integrate | Connecting to hospital portals, notifications, or other systems would require additional Python development. | Some integrations may be supported by existing cloud tools or connectors. |
| Vendor lock-in | We retain control of our models, source code, configuration, and audit logs. | Migration may require rebuilding workflows or replacing services that are specific to the vendor. |




## Discussion (Suha)

Although our CDSS project has successfully implemented the agent workflow, risk prediction models, and clinician override interface, I believe there are still several challenges that would prevent its deployment in a real hospital. Even if our models achieved a strong AUROC, that alone would not guarantee safe clinical decisions. Our evaluations have mainly used synthetic data, and we have not yet validated Sepsis-SAGE on a full MIMIC-IV clinical cohort. In addition, a hospital would require stronger security controls, reliable EHR integration, and testing with clinicians before using the system in patient care.

Another important consideration is the return on investment (ROI). In our Week 11 evaluation, Sepsis-SAGE routed 56.7% of cases to human review, while CardioGuard routed 55.0%. These results suggest that our system still requires considerable human involvement, although the evaluations were conducted using synthetic cases. However, I believe the value of an agentic CDSS should not be measured only by how much work it automates. It may also help clinicians identify missing information, review risk assessments, and maintain records of recommendations and decisions. We would need to measure the actual time saved, implementation costs, and clinical benefits before determining whether this investment is worthwhile.

The FDA's 2025 draft guidance on AI-enabled medical software emphasizes the importance of evaluating these systems throughout their lifecycle, including risk management, validation, documentation, and monitoring after deployment [8]. Our project already includes some useful safety features, such as data verification, controlled escalation, human overrides, and audit logs. However, these features do not mean that our system meets clinical or regulatory requirements. Similarly, Cherecheș (2026) discusses the validation gap between the technical capabilities of autonomous clinical AI agents and the evidence needed to support their safe use in healthcare [9]. I think this is especially relevant to our project because successfully testing the agents does not necessarily prove that they improve patient outcomes.

Finally, moving to an enterprise platform may provide additional tools for security, monitoring, and EHR integration, but it would not automatically solve these clinical validation challenges. Bennett et al. (2023) demonstrated how MIMIC-IV data could be converted into standardized FHIR resources, showing that healthcare interoperability requires careful data mapping and validation [10]. For our project, I would prioritize evaluating the models using real clinical data, improving interoperability, and validating the complete agent workflow before considering an enterprise deployment.


## References

[1] Microsoft. (n.d.). *Review ISO, SOC, and HIPAA compliance — Microsoft Copilot Studio.* Microsoft Learn.
https://learn.microsoft.com/en-us/microsoft-copilot-studio/admin-certification

[2] Amazon Web Services. (2026). *HIPAA eligible services reference.*
https://aws.amazon.com/compliance/hipaa-eligible-services-reference/

[3] Google Cloud. (2026). *HIPAA compliance on Google Cloud and Google Workspace.*
https://docs.cloud.google.com/docs/security/compliance/hipaa

[4] OpenAI. (n.d.). *Getting a Business Associate Agreement for the OpenAI API.* OpenAI Help Center.
https://help.openai.com/en/articles/8660679-how-can-i-get-a-business-associate

[5] Microsoft. (n.d.). *What is the FHIR service in Azure Health Data Services?* Microsoft Learn.
https://learn.microsoft.com/en-us/azure/healthcare-apis/fhir/overview

[6] Google Cloud. (n.d.). *Creating and managing FHIR stores.* Google Cloud Documentation.
https://docs.cloud.google.com/healthcare-api/docs/how-tos/fhir

[7] Amazon Web Services. (n.d.). *Monitor Amazon Bedrock API calls using CloudTrail.* AWS Documentation.
https://docs.aws.amazon.com/bedrock/latest/userguide/logging-using-cloudtrail.html

[8] U.S. Food and Drug Administration. (2025, January). *Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations.* Draft guidance.
https://www.fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing

[9] Cherecheș, R. (2026). Autonomous clinical artificial intelligence and the validation gap: Structural risks and regulatory priorities for European health systems. *European Journal of Public Health, 36*(4), ckag068.
https://doi.org/10.1093/eurpub/ckag068

[10] Bennett, A. M., Ulrich, H., van Damme, P., Wiedekopf, J., & Johnson, A. E. W. (2023). MIMIC-IV on FHIR: Converting a decade of in-patient data into an exchangeable, interoperable format. *Journal of the American Medical Informatics Association, 30*(4), 718–725. https://doi.org/10.1093/jamia/ocad002


[11] Microsoft. (n.d.). *FHIRlink connector.* Microsoft Learn.
https://learn.microsoft.com/en-us/connectors/fhirlink/

[12] Amazon Web Services. (n.d.). *AWS HealthLake frequently asked questions.*
https://aws.amazon.com/healthlake/faqs/
