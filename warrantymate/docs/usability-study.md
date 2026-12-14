# Prospective usability study protocol

**Status: planned study; no participant results are reported in this file.**

The supplied Part 2 document reports two requirements interviews. Those interviews inform the design; they were not tests of the completed prototype. The protocol below can be used for a later formative study after software verification and student review.

## Research questions

1. Can a first-time user register a product without help and understand the calculated expiration date?
2. Can the user retrieve an existing record through search or filters and correctly interpret its warranty status?
3. Does the user understand the difference between an in-app warning, a local save, and an exported backup?
4. Can the user avoid unintended deletion or replacement and recover from invalid input?

The study evaluates this prototype in a small sample. It cannot establish population-wide effects or prove that the interface is universally accessible.

## Participants and session

Recruit three to five consenting adult participants who manage personal electronics or household appliances. Include a range of familiarity with web forms; returning Part 2 participants may take part, but record that prior exposure. Use anonymous participant codes, not names in the public dataset. A session is expected to last approximately 20–30 minutes; this is a scheduling estimate.

Use a laptop and, where available, a smartphone. Record the actual browser, viewport, input method, session date, and assistive technology voluntarily disclosed as relevant to the task. Do not ask participants to disclose real purchase details or private receipts.

## Facilitator preparation

Start a separate browser profile with fictional records. Record the local date used by the app. Use the bundled example file for introductory tasks, and create additional fictional records if testing search in a collection of at least twenty items. Do not clear anyone's personal browser data to prepare a study.

For the reminder task, prepare a product whose estimated expiry is between eight and thirty days after the session date and whose initial reminder period is seven days. This controlled setup makes changing the threshold to thirty observable. If reusing fixed-date examples on a later day, update their dates before the session and record the change.

Check that the prototype loads and that software failures do not prevent the session. Do not claim that this preparation constitutes participant evidence. Show only the normal interface, not the underlying requirement matrix or preferred paths.

## Participant information and consent text

> You are invited to try a student-designed warranty-management prototype using fictional product information. We are evaluating the interface, not your ability. You can skip a question or stop at any time. We will note the task outcome, approximate time, errors, and comments using a participant code. Do not enter real account credentials, receipts, or contact details. Screen or audio recording will be used only if you separately agree. Please ask about anything unclear before you decide whether to take part.

| Consent item | Participant response |
| --- | --- |
| I understand the purpose and agree to participate voluntarily. | ______ |
| I agree to anonymous notes being used in the course report. | ______ |
| Optional: I agree to screen recording for analysis. | ______ |
| Optional: I agree to audio recording for analysis. | ______ |
| Participant code / date | ______ |

Store consent records separately from anonymous observations. Define retention and deletion dates before recruitment in line with course or institutional requirements. Do not upload signed consent forms or identifiable recordings to the public repository.

## Neutral task prompts and success criteria

Give one task at a time. Read the scenario without naming the expected control unless the scenario itself requires it. Ask participants to think aloud if comfortable; record any prompting because it can affect completion time.

| Task | Participant prompt | Observable success | Related requirements |
| --- | --- | --- | --- |
| T1 Register | “You bought fictional Everyday Headphones on the date shown on this card with a twelve-month warranty. Record enough information to check it later.” | A single correct record is saved; required fields and calculated expiry are understood. | 01, 02, 13, 14 |
| T2 Retrieve | “Find the warranty details for the washing machine among these products.” | Correct record opens without facilitator navigation instructions; path is recorded. | 05, 06, 07 |
| T3 Interpret | “Which products should you pay attention to soon? Explain what their labels and remaining days mean.” | Participant distinguishes Active, Expiring Soon, and Expired; understands estimated dates. | 03, 04, 07, 10 |
| T4 Adjust warning | “For this appliance, you would like to see an in-app warning thirty days before the deadline. Set that up.” | Threshold saves as 30; participant explains why classification changes and that email is not sent. | 08, 10, 11 |
| T5 Cancel deletion | “You considered deleting this record but decide to keep it when the confirmation appears.” | Participant cancels; record remains; confidence in the outcome is recorded. | 09, 14 |
| T6 Back up | “Save a copy of your records so you can restore them in another browser later.” | JSON is exported; participant identifies its role and difference from a local save or CSV. | 11, 12 |
| T7 Recover import | “Try the supplied invalid file, then inspect the valid backup. Keep the existing records when asked whether to replace them.” | Invalid import leaves data unchanged; valid import preview is understood and cancelled. | 12, 14 |

For T1, provide a date before the session date. The facilitator's answer sheet should calculate the expected result in advance using the documented date rule. For T3, ensure that each status appears in the study fixture. Preserve tasks that matter if the participant stops early; mark remaining tasks *not attempted*.

## Measurement rules

Start timing when the participant finishes reading the prompt and begins interacting. Stop when the success criterion is reached or the task is abandoned. Record elapsed seconds, task outcome, errors, and prompts. Avoid comparing think-aloud times directly with silent benchmark times.

Use these outcome categories: **independent success**, **success with help**, **unsuccessful**, or **not attempted**. Count an error when an action meaningfully moves away from the task goal or produces an unintended state; record what happened instead of interpreting every pause as an error. Note recoveries separately.

After each task ask: “How easy or difficult was that task?” Use a consistent seven-point scale from 1 = very difficult to 7 = very easy. This is a project ease rating, not a claim to have administered a complete standardized questionnaire. Ask one open question: “What made it easier or harder?”

## Blank observation form

| Field | Entry |
| --- | --- |
| Participant code | ______ |
| Date / device / browser / viewport | ______ |
| Prior exposure to prototype | ______ |
| Fixture and local-date notes | ______ |
| Consent recorded separately | ______ |

| Task | Outcome | Seconds | Errors | Prompts / help | Ease 1–7 | Comment or observation |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | | | | | | |
| T2 | | | | | | |
| T3 | | | | | | |
| T4 | | | | | | |
| T5 | | | | | | |
| T6 | | | | | | |
| T7 | | | | | | |

A machine-readable blank form is also supplied as [usability-results-template.csv](../data/usability-results-template.csv). Its empty cells intentionally contain no study data.

## Post-session questions

1. What was easiest and most confusing?
2. How would you explain “Expiring Soon” to another person?
3. Where do you think the records are saved, and what would happen on another device?
4. What would you do before importing a replacement or clearing browser data?
5. Which task would you expect to use most often?
6. What one change would most improve the experience?

## Analysis and reporting

Report the number of participants and the number who attempted each task. Present counts of independent and assisted completion, median observed task times where meaningful, and recurring confusion with anonymized evidence. Do not silently remove failed attempts or relabel prompted completion as independent success.

Prioritize observed issues by their effect on the task: blocked completion or data loss, repeated errors requiring assistance, recoverable confusion, and minor presentation friction. Explain the severity reasoning rather than presenting an arbitrary score as a validated measure. Map each proposed revision to a finding and requirement. Preserve the distinction between observed findings, participant opinions, and design hypotheses.

No numerical result, quotation, completion-rate claim, or satisfaction score should be inserted into the report until it has actually been collected. For a small formative study, describe limits and avoid claims of statistical generalization.
