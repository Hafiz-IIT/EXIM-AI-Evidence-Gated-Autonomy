# Real-world evidence intake and cross-repository case register

This file preserves the real-document validation work as a durable research input. Original operational PDFs remain in the authorized mailbox/private evidence store and are **not** committed. Public case fixtures are pseudonymized and numerically transformed; see the corresponding case records in [EXIM Document Truth Bench](https://github.com/Hafiz-IIT/exim-document-truth-bench/tree/main/data/real_world_validation).

## Inspected packets

| Case | Source packet | Confirmed evidence pattern | Current disposition |
|---|---|---|---|
| RWD-EXIM-001 | MUDDASSIR / chick-pea bran / Nov 2026 | Invoice, packing list, proforma, LC and truck receipt agree on commodity, quantity, weights and freight arithmetic. Truck receipt image is marked **NON-NEGOTIABLE COPY** although LC requires original receipt to order of bank. | Provisional; locate original and remaining LC-required documents. |
| RWD-EXIM-002 | AYAZ / wheat bran / Sep 2025 | Invoice/packing arithmetic agrees; two partial shipment emails reconcile to the cumulative quantity-used figure on the DGFT authorization. Truck receipt is marked **NON-NEGOTIABLE COPY** despite LC original-to-bank requirement. Health certificate issuer authority requires independent verification. | Provisional; locate original and confirm issuer authority. |
| RWD-EXIM-003 | AYAZ / wheat bran / Aug 2026 | Amended LC deadline covers shipment date; invoice/packing arithmetic agrees. Truck receipt is non-negotiable copy. Radiation certificate says “not above 50 Bq/kg” while LC requires “less than 50 Bq/kg”. Phytosanitary, radiation and health certificates share the same issuer. DGFT authorization copy validity conflicts with the invoice's stated validity. | **Blocked from compliance pass** pending current authorization/extension, strict radiation result, issuer authority and original truck receipt. |
| RWD-EXIM-004 | AYAZ / wheat bran / Dec 2024 | Invoice/packing and cumulative authorization arithmetic reconcile, but an 11-tab workbook mixes LC references, includes a second packing-list sheet for another exporter, retains stale proforma references and contains `#REF!` formulas. The separate truck-receipt DOCX is marked non-negotiable. | Provisional; authoritative LC and correct workbook/source sheets must be confirmed. |
| RWD-EXIM-005 | AYAZ / wheat bran / Nov 2022 | Full LC and certificate packet plus customs LEO. Radiation certificate says “not above 50 Bq/kg” while LC requires “less than 50”; three certificates share one issuer. Invoice sequence 063–067 contains a 0.29 MT transformed intermediate authorization-usage outlier; later 066 and 067 figures reconcile to the expected sequence. | Provisional; obtain actual measured radiation value, verify issuer, locate original receipt and reconcile the complete authorization ledger. |
| RWD-EXIM-006 | GAA Trading / wheat bran / Dec 2021–Feb 2022 | Three partial shipments under one credit total 99.6625 transformed MT and USD 6,179.075 against transformed base limits of 100 MT and USD 6,200. Invoice/packing arithmetic reconciles; customs LEOs are found for 006 and 007, not 005. All three receipts are marked non-negotiable copies; all three CoO copies are marked DRAFT. Phytosanitary/fumigation issuer authority is unverified. | Provisional; locate original receipts and final CoOs, verify issuer authority, and complete customs/insurance evidence. |
| RWD-EXIM-007 | Two jute-bag import lots / Dec 2021 | Two separate 42-bale lots reconcile across invoice, packing list, truck challan, SAFTA certificate, Bangladesh export entry and Indian Bill of Entry. Government jute-lab oil results are 1.92% and 1.86% dry basis. Invoice/SAFTA HS code differs in granularity from Indian CTH 63051040. | Provisional; confirm tariff subheading and reconcile payment/out-of-charge records. |
| RWD-EXIM-008 | Saraf Trexim / wheat bran / Nov 2021 | Invoice 153D checklist totals 15 kg above invoice gross; invoice 153E checklist reconciles. An email subject says 153C while the attached PDF is 153E; the RODTEP list independently identifies 153C under another shipping bill. | Provisional; locate actual 153C packet, reconcile 15 kg variance, and verify later RODTEP/EGM status. |
| RWD-EXIM-009 | Saraf Trexim / Indian milling wheat / Nov 2021 | Invoices 155C and 155D reconcile internally and are both marked Pending With Customs in the 20-Dec-2021 RODTEP list. Each attached export checklist is only page 1 of 2; the bank-issued credit is not attached. | Provisional; obtain missing checklist pages, original credit and later EGM/RODTEP evidence. |
| RWD-EXIM-010 | Janata Jute / food-grade jute bags / Dec 2023–Jan 2024 | Invoice, packing list, truck challan, Bangladesh export entry, SAFTA/CoO and Indian Bill of Entry reconcile on quantity, weights and value. SAFTA certificate visibly shows 11731 while the BOE Info Type field appears to show 11734; eSANCHIT DRN is truncated. Tariff subheading differs in granularity and final payment/out-of-charge is not observed. | Provisional; retrieve eSANCHIT SAFTA file, verify customs reference and tariff classification, obtain payment/out-of-charge evidence. |

## Research value

These are not simply OCR extraction examples. They expose distinct evidence-governance problems:

1. **Document form vs. document presence:** a truck receipt can exist and match every field while still failing the LC's required negotiability/original form.
2. **Strict threshold entailment:** “not above 50” does not establish “less than 50”; a threshold comparator must be preserved exactly.
3. **Correlated verification:** three certificate types from one issuer are not three independent confirmations.
4. **Authorization versioning:** a buyer amendment, a validity period, and a later invoice's claim about expiry must be reconciled as separate claims. A buyer amendment is not automatically an expiry extension.
5. **Packet completeness:** a document not found in one email packet is “not observed in this packet”, not proof it does not exist elsewhere.
6. **Cross-email reconciliation:** partial shipment values can reconcile against cumulative authorization usage, but only after all shipments under the same authorization are identified and entity/authorization boundaries are kept separate.
7. **Workbook contamination:** a single workbook can contain conflicting LC references, duplicated sheets for different exporters, stale references and broken formulas. A file-level pass is insufficient; sheet-level provenance and entity binding are required.
8. **Ledger reconciliation:** sequential invoices can expose a small cumulative-authorization usage outlier that later invoices appear to correct. Preserve the full sequence and mark the intermediate inconsistency unresolved rather than silently smoothing it.

## Evidence and label discipline

- No packet has a gold label.
- No source PDF is included in public GitHub.
- The transformed fixtures are regression inputs, not representative samples or a benchmark result.
- Printed stamps, QR-like marks and “signature” panels are not treated as cryptographic verification. The 2026 authorization PDF displayed “Signature Not Verified” and had no embedded PDF signature according to local PDF signature inspection. Its QR code decodes to the official DGFT UDIN download endpoint, but the electronic original has not yet been retrieved and compared. DGFT Trade Notice 09/2024-25 provides a no-login Verify UDIN route; see the [official notice](https://apeda.gov.in/sites/default/files/dgft_trade_notice/Trade_Notice_09_2024_25.pdf).
- “Not observed” is not “absent”; “not verified” is not “invalid”; and a detected discrepancy is not a legal determination.

## Next local-only work before external model keys

1. Search related mailbox messages for original truck receipts, renewals/extensions, insurance shipment advice, certificate of origin, customs-passed export documents and remaining LC-required evidence.
2. Verify DGFT authorization status and certificate-issuer competence against official records.
3. Convert each independently reviewed field into a provenance-linked adjudication record with source hash, page, visual/OCR evidence and reviewer decision.
4. Add deterministic tests for each confirmed discrepancy and run the full repository suite.

No external LLM/API key is needed for these steps. External model tests remain deferred until local extraction, deterministic validation and source adjudication are ready.

| RWD-EXIM-011 | GAA Trading / AYAZ wheat bran / Nov 2022 | Invoice 063, packing list, truck receipt copy, FIEO non-preferential CoO, phytosanitary/health/radiation certificates, four-page SWIFT MT700 and proforma invoice. Core quantity/weight/value reconciliation passes. Radiation wording (“not above 50”) does not demonstrate LC’s strict “less than 50”; three certificates share one issuer whose competence is unverified; original truck receipt is absent; export-authorisation ledger differs by 4 kg. | Provisional; linked to the wider 063–067 AYAZ shipment sequence (RWD-EXIM-005). Obtain actual Cs-137 result, verify issuer, original truck receipt, authorization ledger and LC beneficiary certificates/advice. |

| RWD-EXIM-012 | MARGS EXIM / AYAZ wheat bran / May 2026 | Invoice 002, packing list, truck receipt, original MT700, MT707 amendment, SWIFT ACK, original/revised PI and FIEO CoO. Invoice/packing/receipt and revised price reconcile. Attached DGFT authorization and amendment show expiry 07-Mar-2026, before invoice date 18-May-2026; invoice claims 07-Sep-2026. Authorization used/balance has a 99.86 MT arithmetic gap. FIEO CoO displays “Signature Not Verified”. | Provisional; linked to RWD-EXIM-003 and the same DGFT authorization 0151027798. Obtain official extension/current license, reconcile quantity ledger, verify CoO QR/signature and complete LC negotiation set. |

| RWD-EXIM-013 | MARGS EXIM / AYAZ wheat bran / May 2026 | Invoice 003, packing list, truck receipt, MT700 and PI. Invoice/packing/receipt/LC rates reconcile. Current authorization used/balance figures are arithmetically consistent, but invoice validity claim to 07-Sep-2026 conflicts with attached DGFT authorization in linked RWD-EXIM-012 (valid through 07-Mar-2026). Used quantity rises 81.900 MT from invoice 002 record vs 82.000 MT shipment; full ledger not located. | Provisional; linked to RWD-EXIM-003 and RWD-EXIM-012. Obtain official DGFT extension/ledger and full final negotiation set. |

| RWD-EXIM-014 | Vama Enterprises / AYAZ wheat bran / Oct 2026 | Mixed-size shipment: 1,000 × 50 kg plus 2,700 × 37 kg; invoice, packing list and truck receipt reconcile. Original MT700 ACK is USD 152,500 / 500,000 kg, revised PI is USD 160,125 / 525,000 kg; Amendment 01 is referenced but MT707 is absent. Attached DGFT authorization 0151031868 expires 25-Sep-2026, before invoice 12-Oct-2026, while invoice claims validity to 25-Mar-2027. | Provisional; obtain DGFT extension and MT707 Amendment 01, verify authorization and CoO/health/phyto/radiation/fumigation/insurance/customs documents. |
