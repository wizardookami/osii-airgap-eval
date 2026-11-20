# NIST SP 800-61r3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management

This document synthesizes recommendations for integrating cybersecurity incident response into organizational risk management activities, organized as a **NIST Cybersecurity Framework (CSF) 2.0 Community Profile** [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].

## Overview and Evolution
Incident response is a critical component of cybersecurity risk management that must be integrated across all organizational operations [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d]. NIST SP 800-61 Revision 3 represents a full rewrite of Revision 2 (2012) to improve usability and remove outdated material [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d]. Key changes include:
*   Shifting focus from specific handling guidelines to recommendations for incorporating incident response into broader cybersecurity risk management [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].
*   Reorganizing content into a CSF 2.0 Community Profile [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].

### Integration with CSF 2.0 Functions
Modern incident response integrates with the six CSF 2.0 Functions [sha2593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d]:
*   **Govern (GV), Identify (ID), and Protect (PR):** Prevent incidents, prepare for handling, reduce impact, and improve via lessons learned [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].
*   **Detect (DE), Respond (RS), and Recover (RC):** Facilitate discovery, management, containment, eradication, and restoration [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].

**Mapping of Previous Life Cycle Phases to CSF 2.0:**
| Previous Phase | CSF 2.0 Functions |
| :--- | :--- |
| Preparation | Govern, Identify (all Categories), Protect |
| Detection & Analysis | Detect, Identify (Improvement Category) |
| Containment, Eradication & Recovery | Respond, Recover, Identify (Improvement Category) |
| Post-Incident Activity | Identify (Improvement Category) |

## Roles and Responsibilities
Successful response requires participation from various parties [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d]:
*   **Leadership:** Oversight and funding.
*   **Incident Handlers:** Verification, evidence collection, and restoration (internal staff, contractors/MSSPs, or third parties).
*   **Technology Professionals:** Architects, engineers, and developers for recovery.
*   **Legal & Human Resources:** Regulatory compliance and personnel risk management.
*   **Public Affairs:** Media engagement.
*   **Asset Owners:** Insights on response and recovery priorities.

## CSF 2.0 Community Profile: High-Priority Elements
Priorities are categorized as **High** (core activity), **Medium** (directly supports), or **Low** (indirectly supports) [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d].

| CSF Function | Category/Subcategory | Focus Area |
| :--- | :--- | :--- |
| **Detect (DE)** | Continuous Monitoring & Adverse Event Analysis | Finding anomalies, using CTI, and declaring incidents [sha256-e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e4