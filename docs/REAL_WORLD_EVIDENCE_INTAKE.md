# Real-world evidence intake and cross-repository case register

This file preserves the real-document validation work as a durable research input. Original operational PDFs remain in the authorized mailbox/private evidence store and are **not** committed. Public case fixtures are pseudonymized and numerically transformed; see the corresponding case records in [EXIM Document Truth Bench](https://github.com/Hafiz-IIT/exim-document-truth-bench/tree/main/data/real_world_validation).

## Inspected packets

| Case | Source packet | Confirmed evidence pattern | Current disposition |
|---|---|---|---|
| RWD-EXIM-001 | MUDDASSIR / chick-pea bran / Nov 2026 | Invoice, packing list, proforma, LC and truck receipt agree on commodity, quantity, weights and freight arithmetic. Truck receipt image is marked **NON-NEGOTIABLE COPY** although LC requires original receipt to order of bank. | Provisional; locate original and remaining LC-required documents. |
| RWD-EXIM-002 | AYAZ / wheat bran / Sep 2025 | Invoice/packing arithmetic agrees; two partial shipment emails reconcile to the cumulative quantity-used figure on the DGFT authorization. Truck receipt is marked **NON-NEGOTIABLE COPY** despite LC original-to-bank requirement. Health certificate issuer authority requires independent verification. | Provisional; locate original and confirm issuer authority. |
| RWD-EXIM-003 | AYAZ / wheat bran / Aug 2026 | Amended LC deadline covers shipment date; invoice/packing arithmetic agrees. Truck receipt is non-negotiable copy. Radiation certificate says “not above 50 Bq/kg” while LC requires “less than 50 Bq/kg”. Phytosanitary, radiation and health certificates share the same issuer. DGFT authorization copy validity conflicts with the invoice's stated validity. | **Blocked from compliance pass** pending current authorization/extension, strict radiation result, issuer authority and original truck receipt. |
| RWD-EXIM-004 | AYAZ / wheat bran / Dec 2024 | Invoice/packing and cumulative authorization arithmetic reconcile, but an 11-tab workbook mixes LC references, includes a second packing-list sheet for another exporter, retains stale proforma references and contains `#REF!` formulas. The separate truck-receipt DOCX is marked non-negotiable. | Provisional; authoritative LC and correct workbook/source sheets must be confirmed. |
| RWD-EXIM-005 | AYAZ / wheat bran / Nov 2022 | Full LC and certificate packet plus customs LEO. Radiation certificate says “not above 50 Bq/kg” while LC requires “less than 50”; three certificates share one issuer. Cross-invoice authorization sequence contains a 0.29 MT transformed intermediate outlier. | Provisional; actual radiation result, issuer authority, original receipt and full authorization ledger need review. |
| RWD-EXIM-005 | AYAZ / wheat bran / Nov 2022 | Full four-page LC and nine-document shipment packet plus customs LEO evidence. The LC says Cs-137 must be strictly below 50 Bq/kg; the radiation certificate says only “not above 50”. Health, phyto and radiation certificates share one issuer. A related authorization sequence has a 0.29 MT intermediate usage outlier. | Provisional; obtain actual test result, verify issuer, locate original receipt and reconcile full licence ledger. |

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
