#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Author the demo scenario document: Harborlight Advisory LLC — August 2026.

Extends the repository's canonical stablecoin-settlement example (records reused verbatim)
into a month of activity: a customer engagement with a reciprocal pair of commitments,
partial receipts across a period end, opening positions asserted from a bank statement and a wallet
snapshot, a second vendor invoice with an agent mis-read corrected by supersession, all three assertion
kinds, a system agent, and seven policies across two frameworks. All parties are fictional.
Output: demo/harborlight-august-2026.openrea.json (reads the repository checkout this script lives in).
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent          # demo/src
DEMO = HERE.parent                              # demo/
REPO = DEMO.parent                              # repository root
canon = json.loads((REPO / "examples" / "stablecoin-settlement.openrea.json").read_text())
by_id = {r["id"]: r for r in canon["records"]}


def h(label):
    return hashlib.sha256(("openrea-demo:" + label).encode()).hexdigest()


def agent(id_, kind, name, recorded_at="2026-08-01T14:00:00Z", **kw):
    r = {"record_type": "agent", "id": id_, "recorded_at": recorded_at, "kind": kind, "name": name}
    r.update(kw)
    return r


def evidence(id_, recorded_at, source, received_at, mime=None, describes=None, label=None, external=None):
    r = {"record_type": "evidence", "id": id_, "recorded_at": recorded_at}
    if external:
        r["external_locator"] = external
    r["content_hash"] = {"algorithm": "sha256", "value": h(label or id_)}
    if mime:
        r["mime_type"] = mime
    r["source"] = source
    r["received_at"] = received_at
    if describes:
        r["describes"] = describes
    return r


def approval(agent_id, at):
    return {"agent": agent_id, "at": at, "action": "accepted"}


records = []

# --- agents ---------------------------------------------------------------
records += [
    by_id["agt_harborlight"],
    by_id["agt_meridian"],
    agent("agt_stratus", "organization", "Stratus Hosting Inc.", roles=["vendor", "payee"]),
    agent("agt_northwind", "organization", "Northwind Clinics LLC", roles=["customer", "payer"],
          identifiers={"jurisdiction": "US-FL", "entity_type": "LLC"}),
    by_id["agt_ap_agent"],
    agent("agt_bank_feed", "system", "Operating bank feed connector", operated_by="agt_harborlight", roles=["observer"],
          metadata={"note": "system agent: posts observations from the bank API; a human accepts them"}),
    by_id["agt_controller"],
]

# --- resources --------------------------------------------------------------
records += [
    by_id["res_usdc_treasury"],
    {"record_type": "resource", "id": "res_operating_checking", "recorded_at": "2026-08-01T14:00:00Z",
     "kind": "fiat_deposit", "unit": "USD", "description": "Operating checking account (…4471)", "fungible": True,
     "custody": {"form": "bank_deposit", "institution": "Example Community Bank"}},
    {"record_type": "resource", "id": "res_advisory_hours", "recorded_at": "2026-08-01T14:00:00Z",
     "kind": "capacity", "unit": "hour", "description": "CFO advisory service capacity", "fungible": True},
]

# --- agreements -------------------------------------------------------------
records += [
    by_id["agr_meridian_msa"],
    {"record_type": "agreement", "id": "agr_northwind_sow", "recorded_at": "2026-08-01T15:05:00Z",
     "parties": ["agt_harborlight", "agt_northwind"], "effective_period": {"start": "2026-08-01", "end": "2026-08-31"},
     "evidence": ["evd_northwind_sow_pdf"], "commitments": ["cmt_northwind_delivery", "cmt_northwind_fee"]},
    {"record_type": "agreement", "id": "agr_stratus_terms", "recorded_at": "2026-08-02T10:02:00Z",
     "parties": ["agt_harborlight", "agt_stratus"], "evidence": ["evd_stratus_order"], "commitments": ["cmt_inv2088_payment"]},
]

# --- evidence ---------------------------------------------------------------
records += [
    evidence("evd_bank_stmt_0731", "2026-08-01T14:02:00Z", "July 2026 bank statement, operating checking (…4471), downloaded from online banking",
             "2026-08-01T13:40:00Z", mime="application/pdf", describes=["res_operating_checking"]),
    evidence("evd_wallet_snapshot_0801", "2026-08-01T14:04:00Z", "on-chain account state for the treasury wallet at 2026-08-01T00:00:00Z, fetched from RPC and snapshotted",
             "2026-08-01T13:55:00Z", mime="application/json", describes=["res_usdc_treasury"],
             external={"type": "onchain_account_state", "chain": "eip155:8453", "uri": "eip155:8453:0x7fA9385bE102ac3EAc297483Dd6233D62b3e1496@34567890"}),
    by_id["evd_msa_pdf"],
    evidence("evd_northwind_sow_pdf", "2026-08-01T15:00:00Z", "countersigned statement of work HL-SOW-2026-08, received by email",
             "2026-08-01T14:48:10Z", mime="application/pdf", describes=["agr_northwind_sow"]),
    evidence("evd_stratus_order", "2026-08-02T10:00:00Z", "order confirmation email from Stratus Hosting (annual hosting plan, billed monthly)",
             "2026-08-02T09:41:00Z", mime="message/rfc822", describes=["agr_stratus_terms"]),
    evidence("evd_inv_hl0142_pdf", "2026-08-04T16:30:00Z", "invoice HL-0142 to Northwind Clinics, issued from the billing system",
             "2026-08-04T16:25:00Z", mime="application/pdf", describes=["cmt_northwind_fee"]),
    by_id["evd_inv2041_pdf"],
    evidence("evd_bank_line_0812", "2026-08-12T13:05:00Z", "bank feed line: ACH CREDIT NORTHWIND CLINICS LLC 3,500.00, snapshotted",
             "2026-08-12T13:02:40Z", mime="application/json", describes=["evt_northwind_receipt_1"]),
    by_id["evd_tx_receipt_8453"],
    evidence("evd_inv2088_pdf", "2026-08-19T09:10:00Z", "vendor invoice INV-2088 (Stratus Hosting) received at ap@ inbox",
             "2026-08-19T09:06:12Z", mime="application/pdf", describes=["cmt_inv2088_payment"]),
    evidence("evd_northwind_acceptance", "2026-08-29T17:00:00Z", "client acceptance email for August deliverables (40.0 hours logged; deliverables accepted)",
             "2026-08-29T16:52:00Z", mime="message/rfc822", describes=["evt_sow_performance"]),
    evidence("evd_bank_line_0903", "2026-09-03T13:05:00Z", "bank feed line: ACH CREDIT NORTHWIND CLINICS LLC 2,500.00, snapshotted",
             "2026-09-03T13:01:15Z", mime="application/json", describes=["evt_northwind_receipt_2"]),
]

# --- commitments ------------------------------------------------------------
cmt_inv2041 = dict(by_id["cmt_inv2041_payment"])
cmt_inv2041["metadata"] = {"invoice_date": "2026-08-05", "expense_account": "Software and data services"}
records += [
    {"record_type": "commitment", "id": "cmt_northwind_delivery", "recorded_at": "2026-08-01T15:05:00Z",
     "commitment_type": "performance_obligation", "obligor": "agt_harborlight", "obligee": "agt_northwind",
     "agreement": "agr_northwind_sow",
     "terms": {"quantity": {"amount": "40", "unit": "hour", "unit_type": "quantity"}, "resource": "res_advisory_hours",
               "for": "CFO advisory services, August 2026, per SOW HL-SOW-2026-08"},
     "due": {"start": "2026-08-01", "end": "2026-08-31"}},
    {"record_type": "commitment", "id": "cmt_northwind_fee", "recorded_at": "2026-08-01T15:05:00Z",
     "commitment_type": "payment_obligation", "obligor": "agt_northwind", "obligee": "agt_harborlight",
     "agreement": "agr_northwind_sow",
     "terms": {"quantity": {"amount": "6000.00", "unit": "USD", "unit_type": "currency"},
               "for": "Fixed fee, CFO advisory August 2026 (invoice HL-0142)"},
     "due": "2026-08-31", "settlement_terms": ["ACH", "check"],
     "metadata": {"invoice_date": "2026-08-04", "revenue_account": "Advisory service revenue"}},
    cmt_inv2041,
    {"record_type": "commitment", "id": "cmt_inv2088_payment", "recorded_at": "2026-08-19T09:12:00Z",
     "commitment_type": "payment_obligation", "obligor": "agt_harborlight", "obligee": "agt_stratus",
     "agreement": "agr_stratus_terms",
     "terms": {"quantity": {"amount": "1810.00", "unit": "USD", "unit_type": "currency"},
               "for": "Cloud hosting, August 2026, invoice INV-2088 (amount as first extracted by the AP agent)"},
     "due": "2026-09-10", "settlement_terms": ["ACH", "card"],
     "metadata": {"invoice_date": "2026-08-19", "expense_account": "Cloud hosting"}},
]

# --- relationships ----------------------------------------------------------
records += [
    {"record_type": "relationship", "id": "rel_northwind_reciprocal", "recorded_at": "2026-08-01T15:06:00Z",
     "from": "cmt_northwind_fee", "to": "cmt_northwind_delivery", "type": "reciprocal"},
]

# --- events -----------------------------------------------------------------
records += [
    {"record_type": "event", "id": "evt_northwind_receipt_1", "recorded_at": "2026-08-12T13:06:00Z",
     "event_type": "receipt", "occurred_at": "2026-08-12T12:58:00Z",
     "participants": [{"agent": "agt_northwind", "role": "payer"}, {"agent": "agt_harborlight", "role": "payee"}],
     "flows": [{"resource": "res_operating_checking", "direction": "increase",
                "quantity": {"amount": "3500.00", "unit": "USD", "unit_type": "currency"},
                "from_agent": "agt_northwind", "to_agent": "agt_harborlight"}],
     "settles": ["cmt_northwind_fee"], "evidence": ["evd_bank_line_0812"]},
    by_id["evt_inv2041_settlement"],
    {"record_type": "event", "id": "evt_sow_performance", "recorded_at": "2026-08-29T17:02:00Z",
     "event_type": "performance", "occurred_at": "2026-08-29T16:52:00Z",
     "effective_period": {"start": "2026-08-01", "end": "2026-08-31"},
     "participants": [{"agent": "agt_harborlight", "role": "provider"}, {"agent": "agt_northwind", "role": "client"}],
     "flows": [{"resource": "res_advisory_hours", "direction": "decrease",
                "quantity": {"amount": "40", "unit": "hour", "unit_type": "quantity"},
                "from_agent": "agt_harborlight", "to_agent": "agt_northwind"}],
     "fulfills": ["cmt_northwind_delivery"], "evidence": ["evd_northwind_acceptance"]},
    {"record_type": "event", "id": "evt_northwind_receipt_2", "recorded_at": "2026-09-03T13:06:00Z",
     "event_type": "receipt", "occurred_at": "2026-09-03T12:55:00Z",
     "participants": [{"agent": "agt_northwind", "role": "payer"}, {"agent": "agt_harborlight", "role": "payee"}],
     "flows": [{"resource": "res_operating_checking", "direction": "increase",
                "quantity": {"amount": "2500.00", "unit": "USD", "unit_type": "currency"},
                "from_agent": "agt_northwind", "to_agent": "agt_harborlight"}],
     "settles": ["cmt_northwind_fee"], "evidence": ["evd_bank_line_0903"]},
]

# --- assertions -------------------------------------------------------------
records += [
    {"record_type": "assertion", "id": "ast_opening_cash", "recorded_at": "2026-08-01T14:03:00Z",
     "subject": {"record": "res_operating_checking", "attribute": "opening_balance"}, "asserted_by": "agt_controller",
     "asserted_at": "2026-08-01T14:02:30Z", "kind": "observation",
     "claim": {"opening_balance": "25000.00", "unit": "USD", "as_of": "2026-08-01"}, "evidence": ["evd_bank_stmt_0731"],
     "status": "accepted", "approvals": [approval("agt_controller", "2026-08-01T14:02:30Z")]},
    {"record_type": "assertion", "id": "ast_opening_usdc_qty", "recorded_at": "2026-08-01T14:05:00Z",
     "subject": {"record": "res_usdc_treasury", "attribute": "opening_balance"}, "asserted_by": "agt_ap_agent",
     "asserted_at": "2026-08-01T14:04:30Z", "kind": "observation",
     "claim": {"opening_balance": "12000.000000", "unit": "USDC", "as_of": "2026-08-01"}, "confidence": 0.99,
     "evidence": ["evd_wallet_snapshot_0801"], "status": "accepted", "approvals": [approval("agt_controller", "2026-08-01T14:30:00Z")]},
    {"record_type": "assertion", "id": "ast_opening_usdc_value", "recorded_at": "2026-08-01T14:06:00Z",
     "subject": {"record": "res_usdc_treasury", "attribute": "opening_value_usd"}, "asserted_by": "agt_controller",
     "asserted_at": "2026-08-01T14:05:30Z", "kind": "estimate",
     "claim": {"opening_value_usd": "12000.00", "rate": "1.0000 USD/USDC"},
     "basis": "Issuer redemption at par; 12,000.000000 USDC per the wallet snapshot; market range 0.9998-1.0001 USD on 2026-08-01, difference to par immaterial.",
     "evidence": ["evd_wallet_snapshot_0801"], "status": "accepted", "approvals": [approval("agt_controller", "2026-08-01T14:05:30Z")]},
    {"record_type": "assertion", "id": "ast_northwind_sow_observed", "recorded_at": "2026-08-01T15:07:00Z",
     "subject": "agr_northwind_sow", "asserted_by": "agt_controller", "asserted_at": "2026-08-01T15:06:30Z",
     "kind": "observation", "claim": {"executed": True}, "evidence": ["evd_northwind_sow_pdf"], "status": "accepted",
     "approvals": [approval("agt_controller", "2026-08-01T15:06:30Z")]},
    {"record_type": "assertion", "id": "ast_northwind_delivery_observed", "recorded_at": "2026-08-01T15:08:00Z",
     "subject": "cmt_northwind_delivery", "asserted_by": "agt_controller", "asserted_at": "2026-08-01T15:07:00Z",
     "kind": "observation", "claim": {"exists": True, "hours": "40"}, "evidence": ["evd_northwind_sow_pdf"], "status": "accepted",
     "approvals": [approval("agt_controller", "2026-08-01T15:07:00Z")]},
    {"record_type": "assertion", "id": "ast_northwind_fee_observed", "recorded_at": "2026-08-04T16:32:00Z",
     "subject": "cmt_northwind_fee", "asserted_by": "agt_ap_agent", "asserted_at": "2026-08-04T16:31:00Z",
     "kind": "observation", "claim": {"exists": True, "amount": "6000.00 USD", "due": "2026-08-31"}, "confidence": 0.98,
     "evidence": ["evd_inv_hl0142_pdf"], "status": "accepted",
     "approvals": [approval("agt_controller", "2026-08-04T18:10:00Z")]},
    by_id["ast_inv2041_received"],
    {"record_type": "assertion", "id": "ast_receipt1_observed", "recorded_at": "2026-08-12T13:07:00Z",
     "subject": "evt_northwind_receipt_1", "asserted_by": "agt_bank_feed", "asserted_at": "2026-08-12T13:06:30Z",
     "kind": "observation", "claim": {"occurred": True, "amount": "3500.00 USD"}, "evidence": ["evd_bank_line_0812"],
     "status": "accepted", "approvals": [approval("agt_controller", "2026-08-12T15:40:00Z")]},
    by_id["ast_settlement_observed"],
    by_id["ast_usdc_usd_measurement"],
    {"record_type": "assertion", "id": "ast_inv2088_received_v1", "recorded_at": "2026-08-19T09:13:00Z",
     "subject": "cmt_inv2088_payment", "asserted_by": "agt_ap_agent", "asserted_at": "2026-08-19T09:12:30Z",
     "kind": "observation", "claim": {"exists": True, "amount": "1810.00 USD", "due": "2026-09-10"}, "confidence": 0.91,
     "evidence": ["evd_inv2088_pdf"], "status": "superseded",
     "approvals": [approval("agt_controller", "2026-08-19T11:05:00Z")]},
    {"record_type": "assertion", "id": "ast_inv2088_received_v2", "recorded_at": "2026-08-21T10:20:00Z",
     "subject": "cmt_inv2088_payment", "asserted_by": "agt_controller", "asserted_at": "2026-08-21T10:19:00Z",
     "kind": "observation",
     "claim": {"exists": True, "amount": "1180.00 USD", "due": "2026-09-10",
               "note": "Amount re-read from the invoice PDF: 1,180.00, not 1,810.00 (digit transposition in the agent's extraction)."},
     "evidence": ["evd_inv2088_pdf"], "status": "accepted", "supersedes": "ast_inv2088_received_v1",
     "approvals": [approval("agt_controller", "2026-08-21T10:19:00Z")]},
    {"record_type": "assertion", "id": "ast_sow_performed", "recorded_at": "2026-08-29T17:03:00Z",
     "subject": "evt_sow_performance", "asserted_by": "agt_controller", "asserted_at": "2026-08-29T17:02:30Z",
     "kind": "observation", "claim": {"occurred": True, "hours_delivered": "40"}, "evidence": ["evd_northwind_acceptance"],
     "status": "accepted", "approvals": [approval("agt_controller", "2026-08-29T17:02:30Z")]},
    {"record_type": "assertion", "id": "ast_northwind_collectibility", "recorded_at": "2026-08-29T17:05:00Z",
     "subject": {"record": "cmt_northwind_fee", "attribute": "collectibility"}, "asserted_by": "agt_controller",
     "asserted_at": "2026-08-29T17:04:00Z", "kind": "judgment", "claim": {"collectible": True},
     "basis": "Customer in good standing: two prior engagements paid within terms; 3,500.00 already received against HL-0142; no disputes raised at acceptance.",
     "evidence": ["evd_bank_line_0812", "evd_northwind_acceptance"], "status": "accepted",
     "approvals": [approval("agt_controller", "2026-08-29T17:04:00Z")]},
    {"record_type": "assertion", "id": "ast_receipt2_observed", "recorded_at": "2026-09-03T13:07:00Z",
     "subject": "evt_northwind_receipt_2", "asserted_by": "agt_bank_feed", "asserted_at": "2026-09-03T13:06:30Z",
     "kind": "observation", "claim": {"occurred": True, "amount": "2500.00 USD"}, "evidence": ["evd_bank_line_0903"],
     "status": "accepted", "approvals": [approval("agt_controller", "2026-09-03T15:10:00Z")]},
]

# --- policies ---------------------------------------------------------------
records += [
    {"record_type": "policy", "id": "pol_usgaap_opening_balances", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "US_GAAP", "version": "0.1",
     "applies_when": {"record_type": "resource", "has_attribute": "opening_balance"},
     "required_evidence": ["bank statement or account-state snapshot", "measurement basis for non-currency resources"],
     "outputs": ["opening_balance_recognition"], "logic_ref": "policies/us-gaap/opening-balances@0.1"},
    {"record_type": "policy", "id": "pol_mgmt_opening_balances", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "MGMT", "version": "0.1",
     "applies_when": {"record_type": "resource", "has_attribute": "opening_balance"},
     "outputs": ["opening_position"], "logic_ref": "policies/mgmt/opening-balances@0.1"},
    by_id["pol_usgaap_da_settlement"],
    {"record_type": "policy", "id": "pol_usgaap_vendor_invoice", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "US_GAAP", "version": "0.1",
     "applies_when": {"record_type": "commitment", "commitment_type": "payment_obligation", "obligor": "reporting_entity"},
     "required_evidence": ["vendor invoice"], "outputs": ["expense_recognition", "payable_recognition"],
     "logic_ref": "policies/us-gaap/vendor-invoice-recognition@0.1"},
    {"record_type": "policy", "id": "pol_usgaap_fiat_settlement", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "US_GAAP", "version": "0.1",
     "applies_when": {"event_type_in": ["settlement", "receipt"], "flow_unit_type": "currency"},
     "required_evidence": ["bank transaction"], "outputs": ["payable_relief", "receivable_relief", "cash_movement"],
     "logic_ref": "policies/us-gaap/fiat-settlement@0.1"},
    {"record_type": "policy", "id": "pol_usgaap_service_revenue", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "US_GAAP", "version": "0.1",
     "applies_when": {"record_type": "commitment", "commitment_type": "payment_obligation", "obligee": "reporting_entity",
                      "reciprocal_commitment_fulfilled": True},
     "required_evidence": ["customer invoice", "performance evidence", "collectibility judgment"],
     "outputs": ["revenue_recognition", "receivable_recognition"],
     "logic_ref": "policies/us-gaap/service-revenue@0.1"},
    {"record_type": "policy", "id": "pol_mgmt_cash_view", "recorded_at": "2026-08-01T14:10:00Z",
     "framework": "MGMT", "version": "0.1",
     "applies_when": {"event_type_in": ["settlement", "receipt"], "flow_unit_type_in": ["currency", "token"]},
     "outputs": ["cash_in", "cash_out"], "logic_ref": "policies/mgmt/cash-basis@0.1"},
]

doc = {
    "openrea_version": "0.1-draft",
    "description": ("Demo scenario — Harborlight Advisory LLC, August 2026. Extends the canonical stablecoin-settlement example "
                    "(its records appear verbatim, plus metadata hints on one commitment) into a month of activity: a customer "
                    "engagement with reciprocal commitments, partial receipts across a period end, a second vendor invoice whose "
                    "amount an agent mis-read and a human corrected by supersession, all three assertion kinds, a system agent, "
                    "opening positions asserted from a bank statement and a wallet snapshot, and seven policies across two frameworks. All parties are fictional."),
    "records": records,
    "demo": {"non_normative": True, "reporting_entity": "agt_harborlight",
             "period": {"start": "2026-08-01", "end": "2026-08-31"},
             "note": "Non-normative hints for the demo UI; ignored by validators (the schema permits additional top-level keys)."},
}
out = DEMO / "harborlight-august-2026.openrea.json"
out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", out, "records:", len(records))
