chunk1 = """TRANSCRIPT START
Date: Oct 12, 2024
Attendees: Sarah (Project Manager), Mike (RPA Lead), Dave (Operations), Linda (HR - optional)

Sarah: Alright, let's get started. The goal of today is to walk through the new 'Invoice-to-Cash' workflow. We need to make sure everyone understands the handovers. Before that, Linda, do you have that update on the holiday party?
Linda: Yes! We decided on a 'Retro 80s' theme. Please tell your teams to RSVP by Friday. Also, the parking lot is being repaved next week, so park in Lot B.
Sarah: Noted. Okay, back to the process. Mike, walk us through the ingestion phase.

Mike: Sure. So, the process actually triggers externally. We don't control the start. It happens when the **Vendor sends the invoice PDF via email to 'invoices@globalcorp.com' (Step 1)**.
Dave: Wait, what if they send it to my personal email?
Mike: They shouldn't. If they do, you have to manually forward it. But the happy path is the generic inbox.
Dave: Got it. And the coffee machine on the 4th floor is broken again, by the way.
Sarah: I'll put in a ticket. Go on, Mike.

Mike: Once it hits that inbox, we don't want humans touching it. We configured an **Outlook auto-forward rule that instantly triggers and sends the email to the UiPath Bot Queue (Step 2)**.
Dave: Is that the "Orchestrator" thing you keep talking about?
Mike: Exactly. The queue item holds the email metadata.
Sarah: I have a hard stop at 2:00 PM for the marketing sync. Let's speed up.

Mike: Right. So, the bot—we call him 'Bot-Alpha'—picks up the transaction. It opens the email and **downloads the attachment to the local temp folder C:\Temp\Invoices (Step 3)**.
Dave: Why C drive? Shouldn't it be on the network share?
Mike: Latency issues. We found that saving locally prevents file corruption during the read phase.
Linda: I have to drop off. Don't forget the potluck signup!
(Linda left the chat)

Mike: After the file is local, the bot initializes the OCR engine. specifically, **ABBYY FlexiCapture opens the PDF and performs the OCR extraction (Step 4)**. It pulls the PO number, date, and total amount.
Sarah: Does ABBYY handle handwritten invoices?
Mike: Poorly. We are advising vendors to use digital PDFs only.
Dave: I have a meeting with Acme Corp next week, I'll mention that. 
Sarah: Okay, let's pause here. I need to review the budget for the Q4 licensing before we discuss the validation steps. 

[TRANSCRIPT ENDS]"""

chunk2 = """GlobalCorp Internal Wiki > Finance > Automation Procedures > SOP-005

TITLE: Handling Invoice Data Validation Errors
LAST UPDATED: Nov 01, 2024
OWNER: Accounts Payable Team

1. PURPOSE
The purpose of this document is to guide the AP Clerks on what to do when the Robot cannot read an invoice. 
*Note: Please remember that casual Fridays still require closed-toe shoes.*

2. AUTOMATED LOGIC (BACKGROUND)
Before the invoice reaches you, the system performs a quality check. 
The **Confidence score is calculated by the OCR engine. If the score is less than 80%, the item is moved to the 'Manual Review' folder (Step 5)**.
If the score is above 80%, it skips human interaction entirely. We are currently seeing a 92% pass rate. 

3. YOUR RESPONSIBILITIES
If you receive a notification in your tray, follow these steps:

A. Login to the workstation.
B. Ensure your VPN is active (Cisco AnyConnect).
C. **Open the verification interface (FlexiStation) and manually correct the OCR fields (Step 6)**. 
   - Common errors include: mistaking '5' for 'S', or reading the tax amount as the total.
   - Please do not browse social media while the station is open; it consumes license seats.

D. Once you have confirmed the data matches the image on the screen:
   - **Click the 'Submit' button to release the batch back to the bot (Step 7)**.
   - Do not click 'Delete' unless it is spam.

4. WHAT HAPPENS NEXT?
Once you click Submit, you are done. You can go back to other tasks (or grab a donut).
The automation takes over immediately. 
The **Bot logs into SAP S/4HANA using the 'Finance_Service_User' credentials (Step 8)**.
*Important:* Never try to log in with this service user manually. It will lock the account and IT will be very angry.

5. KNOWN ISSUES
- The screen flickers on Windows 11. IT is aware.
- The break room microwave smells like burnt popcorn. Please clean it.

[END OF PAGE]"""

chunk3 = """From: Senior Developer (RPA)
To: Finance Manager
CC: IT Support
Subject: RE: Why are invoices getting stuck in SAP?

Hi Karen,

I looked into the logs regarding your complaint. It seems the process is working as designed, but the business rules are triggering blocks.

To clarify what the bot is doing:
After logging in, the **Bot navigates to Transaction Code MIRO (Enter Incoming Invoice) (Step 9)**. This is the standard T-Code we agreed upon during the requirements phase. 

Then, the **Bot inputs the PO Number extracted from the invoice header (Step 10)** into the reference field. 
(Side note: We noticed some vendors are putting the PO number in the footer. The bot struggles with that. Can we send a communication to vendors?)

Once the data is in, the system logic takes over. The **System performs a 'Three-Way Match' check against the Goods Receipt (Step 11)**. 
This checks:
1. Invoice Price
2. PO Price
3. Goods Receipt Quantity

This is where your issue is. 
In the cases you flagged, there is a price discrepancy. The rule we hard-coded is: **If price variance > 5%, the invoice is flagged with 'Block Payment - R' status (Step 12)**.

We cannot change this 5% threshold without approval from the CFO. 
Also, did anyone see my stapler? It's a red Swingline.

Regards,
Dev Team

---------------------------------------
From: Finance Manager
To: Senior Developer (RPA)
Subject: Why are invoices getting stuck in SAP?

We have 50 invoices pending payment. The system is blocking them. Please fix this ASAP. 
Also, don't forget the team building event at the bowling alley tonight.

Karen"""

chunk4 = """PROJECT: Finance Transformation
DOCUMENT: To-Be Process Flow (Variance Approvals)
VERSION: 1.4

1. OVERVIEW
This section describes how we handle invoices that fail the 3-way match (the "Blocked" invoices mentioned in the previous section).

2. NOTIFICATION LAYER
We cannot expect managers to stare at SAP all day. We need a push notification.
Requirement: When a block occurs, **an email notification is sent to the Purchasing Manager via SMTP server 192.168.1.55 (Step 13)**.
*Note for IT: Please whitelist this IP address on the firewall.*
The email must contain the Invoice Number, Vendor Name, and Variance Amount.

3. APPROVAL ACTION
The manager will receive the email. They should not reply to the email.
Instead, the **Purchasing Manager logs into the Fiori App to approve the variance (Step 14)**.
There was a debate about using a mobile app, but for security reasons, we are sticking to the desktop Fiori interface for now.

4. SYSTEM REACTION
Once the manager clicks "Approve":
The system must automatically lift the restriction. 
Technically, the **Block is removed in SAP table BSEG, field ZLSCH (Step 15)**.
(Note to developers: Ensure you are updating the correct line item, not the whole document header).

5. PAYMENT SCHEDULING
Once the block is gone, the invoice is ready for cash disbursement.
We do not pay immediately. We pay weekly to optimize cash flow.
The **ERP system schedules the payment run (F110) for the next Friday (Step 16)**.

6. OUT OF SCOPE
- Handling of currency conversion (handled by Treasury team).
- Ordering pizza for late-night testing (handled by Sarah).

[END OF SECTION]"""

chunk5 = """"INTERNAL AUDIT REPORT - Q3 2024
CONFIDENTIAL
Auditor: James W.

EXECUTIVE SUMMARY
The automated payment process is stable. However, we found three instances where users shared passwords. This must stop.

DETAILED FINDINGS: BANKING INTERFACE

1. Payment Generation
The F110 run executed successfully on all Fridays this quarter. 
The process is: **Payment file (ISO 20022 XML) is generated and sent to the Bank SFTP (Step 17)**.
We verified that the XML tags comply with the new SEPA regulations. The connection to the bank is encrypted via SSH keys.

2. Acknowledgement Loop
We noticed a delay in receiving confirmations last month. This was due to a bank-side maintenance window. 
Normally, the **Bank sends back an acknowledgement file (PAIN.002) (Step 18)** within 15 minutes.
We recommend setting up an alert if the PAIN.002 file is not received within 1 hour.

3. Reconciliation
Once the bank confirms they have the money, we close the loop in our ledger.
**SAP updates the invoice status to 'Cleared' (Green light icon) (Step 19)**.
At this point, the vendor has been paid. 

4. DATA RETENTION & COMPLIANCE
Our legal team requires us to keep logs for 7 years. 
However, we don't want to clog up the production database.
Therefore, after the process ends, the **audit log is archived to Azure Blob Storage container 'finance-logs-2024' (Step 20)**.

5. MISCELLANEOUS OBSERVATIONS
- The break room fridge temperature is 2 degrees too high.
- Several employees are using "Password123" as their password.
- The fire extinguisher in the hallway expired in 2021.

RECOMMENDATIONS
Proceed with the rollout to the European division next month.

[END OF REPORT]"""

test_input = [chunk1, chunk2, chunk3, chunk4, chunk5]
