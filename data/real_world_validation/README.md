# Real-document validation intake (controlled, redacted)

This directory records the first document packet inspected from the connected operational mailbox. The source packet is a real export transaction, not a synthetic benchmark. **The original PDFs are not committed here**: they contain commercially sensitive party, bank, address, account, tax and shipment identifiers. A separate private evidence store must retain originals and exact hashes; this public repository contains only a transformed fixture and the validation findings needed to reproduce the reasoning.

## Packet inspected

Five attachments from one 26 November 2026 email were opened and inspected page-by-page, including the scanned pages that text extraction could not parse:

1. Commercial invoice (1 page)
2. Packing list (1 page)
3. Truck receipt (1 page; visibly marked **NON-NEGOTIABLE COPY**)
4. Documentary credit / LC (3 pages; machine-readable SWIFT text)
5. Proforma invoice (1 page)

The email body identifies the transaction as a a chick-pea-bran shipment and names the invoice, LC and proforma identifiers. The packet was cross-read against the actual page images, not classified by attachment filename alone.

## Cross-document checks

| Check | Evidence observed | Assessment |
|---|---|---|
| Commodity | Chick pea bran, animal-feed grade, HS 2302.50.00 | Consistent across invoice, packing list, proforma and LC |
| Quantity | 60 MT; 2,400 bags × 25 kg | Arithmetic and document values agree |
| Net / gross | 60,000 kg net; 60,240 kg gross | Invoice, packing list and truck receipt agree |
| Unit price / freight | USD 0.430/kg goods + USD 0.005/kg freight | Proforma, invoice and LC agree; total USD 26,100 |
| LC reference | LC 093126010527, issued 23 Nov 2026 | Invoice and packing list cite the same LC; shipment document dates are after issue |
| Truck receipt | Receipt 212714 dated 26 Nov 2026; freight-prepaid marking visible | Receipt identity, date, weights and freight-prepaid marking align |
| **Negotiability / original requirement** | Submitted truck-receipt image is explicitly labelled **NON-NEGOTIABLE COPY** | **Potential documentary discrepancy:** LC clause 46(2) requires an original truck receipt drawn or endorsed to the order of the issuing bank. The inspected copy does not satisfy that stated form. A separate original may exist outside this email packet; its existence has not been established. |
| Other LC-required documents | LC also calls for certificate of origin, shipment advice/courier evidence, phytosanitary, radioactivity, health/fitness, fumigation and other certificates | Not present among these five attachments. This is a packet-completeness gap, not proof that the documents do not exist elsewhere. |

## Interpretation discipline

- The **non-negotiable copy vs original-to-bank requirement** is the only material mismatch established from the inspected five-file packet.
- Do not mark the shipment as globally compliant or non-compliant based on this partial email packet.
- Do not infer missing documents from filenames. Search the surrounding email thread and related messages for the other required instruments before assigning a final discrepancy status.
- The real source PDFs remain private. The JSON fixture is deliberately transformed (including consistently perturbed numeric values) and must never be represented as raw source data or an exact transaction record.
- Human adjudication by an experienced customs/documentation professional is still required before calling any label gold-standard.

## Reproduction

Run the repository's deterministic test suite and the real-document fixture checks. External model/API tests are a later stage, after this local evidence preparation and deterministic validation are complete.
