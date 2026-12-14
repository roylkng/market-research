"""Build a bounded, source-linked market event board from retained originals.

This is a deterministic presentation of explicit reviewed judgments. It does not
classify unreviewed feed rows or modify forecasts, runtime state or investments.
"""
from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def read(path):
    return json.loads((ROOT / path).read_text())


def write(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


DESCRIPTORS = {
    "ULTRACEMCO": {
        "title": "Future cement supply expands",
        "family": "CAPACITY",
        "stage": "APPROVED_FUTURE_INVESTMENT",
        "headline": "₹13,779 crore approved for 30 mtpa",
        "facts": "Board-approved expansion is planned in phases during FY29 to FY31. It is separate from 32.8 mtpa already under implementation for FY28. Existing global grey capacity is 210.1 mtpa.",
        "issuer_claim": "Management projects 7 to 8% industry demand growth and about 23% project post-tax IRR. Neither is an independently verified outcome or a stock return.",
        "inference": "The disclosure creates both a future supply question for regional cement pricing and a potential equipment-procurement question. No supplier award is established.",
        "next_observation": "Region-specific commissioning, demand, realized cement prices, actual capex and identified supplier orders.",
        "decision_effect": "Add sector supply and capital-allocation watch. No new stock recommendation.",
        "do_not_infer": "Do not call 272.9 mtpa current operating capacity or attribute unconfirmed sales to suppliers.",
        "source_pages": [2, 5, 6, 7, 8, 10, 11, 13, 14],
    },
    "SHAKTIPUMP": {
        "title": "A factory moves into operation",
        "family": "CAPACITY",
        "stage": "COMMISSIONED_CAPACITY",
        "headline": "0.5 GW solar-module facility operational",
        "facts": "The wholly owned subsidiary reports completed trial runs and an operational 0.5 GW module facility in December. The separate 2.2 GW cell-and-module project remains planned for FY28.",
        "issuer_claim": "Captive pump supply, reduced external dependence and rooftop sales are the stated strategic opportunities.",
        "inference": "Physical execution risk has narrowed. Utilization, product yield, margin retained and customer cash have not yet been demonstrated by this filing.",
        "next_observation": "Commercial output, captive versus external sales, yield, incremental contribution, collections and remaining funding.",
        "decision_effect": "Add operating-economics diligence lead. No valuation or purchase conclusion.",
        "do_not_infer": "The planned 2.2 GW facility is not commissioned. Nameplate capacity is not sold output.",
        "source_pages": [1, 2],
    },
    "AURIONPRO": {
        "title": "A multiyear banking contract",
        "family": "CUSTOMER_DEMAND",
        "stage": "CONTRACTED_TOTAL_VALUE",
        "headline": "USD7 million total contract over five years",
        "facts": "An unnamed Southeast Asian bank contracted for iCashpro licensing, implementation, maintenance and support over five years. The amount excludes GST and recoverable costs.",
        "issuer_claim": "The filing describes a digital cash-management and transaction-banking deployment. The customer identity is withheld for confidentiality.",
        "inference": "This supports a customer-demand observation. It does not establish annual recurring revenue, profit or collected cash of USD7 million.",
        "next_observation": "License and service revenue allocation, delivery milestones, collections, implementation cost and renewal economics.",
        "decision_effect": "Add contract-conversion watch. No earnings forecast inferred from the headline.",
        "do_not_infer": "Do not annualize the full contract amount or treat all components as perpetual recurring revenue.",
        "source_pages": [1, 2],
    },
    "ASIANENE": {
        "title": "Field-services agreement signed",
        "family": "CUSTOMER_DEMAND",
        "stage": "CONTRACT_WITH_ESTIMATED_CEILING",
        "headline": "Up to ₹80 crore initially estimated over three years",
        "facts": "The 14 December agreement with LNG Bharat covers selected onshore KG Basin wells, initially for three years with possible mutual extension.",
        "issuer_claim": "The issuer describes an initial estimated contract value of approximately up to ₹80 crore.",
        "inference": "A contract exists, while realized work volume and cash conversion remain open. This is distinct from the 13 December regulatory-approval item in the earlier automated inbox.",
        "next_observation": "Work orders or call-offs, mobilization, billable milestones, project contribution, receivables and collections.",
        "decision_effect": "Add bounded order-conversion watch. No full-company recommendation.",
        "do_not_infer": "An estimated ceiling is not guaranteed revenue or cash. A straight-line annual amount is not a forecast.",
        "source_pages": [1, 2],
    },
    "GABRIEL": {
        "title": "Sanand production interruption",
        "family": "OPERATING_RISK",
        "stage": "DISRUPTION_WITH_PARTIAL_RESTART",
        "headline": "Powder-coating area temporarily suspended",
        "facts": "A 13 December fire affected the Sanand powder-coating water dry-off oven. Other areas had resumed, while the affected area awaited inspection.",
        "issuer_claim": "The issuer expects no material financial impact and says insurance is adequate. Damage assessment was still in progress.",
        "inference": "The useful test is customer continuity and the actual recovery cost. The expectation of immaterial impact is not an independently established zero loss.",
        "next_observation": "Restart confirmation, customer delivery continuity, assessed loss and insurance settlement.",
        "decision_effect": "Add adverse-event watch. No unverified contagion to Pricol or Sharda.",
        "do_not_infer": "A shared industry or geography does not establish a supplier dependency or an insurance cash receipt.",
        "source_pages": [1, 2],
    },
    "ELGIRUBCO": {
        "title": "Land-sale execution completed",
        "family": "CAPITAL_ALLOCATION",
        "stage": "ASSET_SALE_COMPLETED_GROSS_CONSIDERATION",
        "headline": "3.25 acres sold for ₹172.25 crore",
        "facts": "The company reports executing the sale deed on 14 December for part of its previously announced Trichy Road land-disposal program. The buyer is an unrelated Apollo hospital entity.",
        "issuer_claim": "The original program was intended to reduce debt. This filing reports the completed tranche and gross consideration.",
        "inference": "The amount merits balance-sheet diligence. Gross property value cannot be added to equity without tax, prior receipts, debt, guarantees and the ongoing business.",
        "next_observation": "Net proceeds received and deployed, sold-parcel security release, remaining claims and the rubber business's cash after financing.",
        "decision_effect": "Promote to bounded asset-realization diligence. The accompanying Elgi record determines the actual research disposition.",
        "do_not_infer": "Do not treat the full gross amount as new unencumbered cash or recurring rubber profit. Apollo Hospitals is not Tega's Apollo investment entity.",
        "source_pages": [1, 2, 3],
    },
    "GESHIP": {
        "title": "Actual capital return completed",
        "family": "CAPITAL_ALLOCATION",
        "stage": "BUYBACK_PAID_AND_EXTINGUISHED_REPORTED",
        "headline": "₹735.61 crore spent, 5.006 million shares extinguished",
        "facts": "The post-buyback advertisement reports 5,005,958 shares bought and extinguished, ₹735.6093 crore spent excluding costs, and completed pay-out formalities. The open-market program closed on 11 December.",
        "issuer_claim": "These are the company's reported completion and settlement quantities. The ₹900 crore figure was the authorization ceiling.",
        "inference": "The fully paid-up share count falls 3.5064%. Final completion and consideration now extend the earlier October-capital evidence. Remaining cash and value accretion still require analysis.",
        "next_observation": "Post-buyback cash and debt, fleet investment needs and cash available to continuing shareholders.",
        "decision_effect": "Append to the selected 18 November price-sensitive pass at ₹1,530.60. Its dated judgment is retained without a current-price valuation refresh or purchase promotion. See the prior-linkage record.",
        "do_not_infer": "Unused authorization is not cash. Do not deduct all cumulative program expenditure again from a September cash balance already reflecting earlier payments. Cancellation alone does not prove value creation.",
        "source_pages": [2],
    },
}


def main():
    feed_path = ROOT / "watchlist/announcements-2026-12-14.json"
    feed = json.loads(feed_path.read_text())
    feed_hash = hashlib.sha256(feed_path.read_bytes()).hexdigest()
    reviewed_at = dt.datetime.now(dt.UTC).isoformat()
    events = []
    for symbol, descriptor in DESCRIPTORS.items():
        receipt = read(f"broad_market/{symbol}-receipt.json")
        row = feed[receipt["row_index_zero_based"]]
        assert row["seq_id"] == receipt["row"]["seq_id"]
        assert receipt["source_response_sha256"] == feed_hash
        pdf = ROOT / "broad_market" / receipt["original"]
        assert hashlib.sha256(pdf.read_bytes()).hexdigest() == receipt["sha256"]
        public = dt.datetime.strptime(row["exchdisstime"], "%d-%b-%Y %H:%M:%S").replace(tzinfo=IST)
        events.append({
            "event_id": f"NSE-{row['seq_id']}", "symbol": symbol,
            "isin": row["sm_isin"], "issuer_name": row["sm_name"],
            "exchange_subject": row["desc"], **descriptor,
            "source_url": receipt["requested_url"],
            "source_path": f"broad_market/{receipt['original']}",
            "source_sha256": receipt["sha256"],
            "exchange_received_at_ist": dt.datetime.strptime(row["an_dt"], "%d-%b-%Y %H:%M:%S").replace(tzinfo=IST).isoformat(),
            "exchange_disseminated_at_ist": public.isoformat(),
            "source_acquired_at_utc": receipt["captured_at_utc"],
            "review_recorded_at_utc": reviewed_at,
            "after_14_dec_regular_close": public.time() > dt.time(15, 30),
            "same_session_price_reaction_established": False,
            "manual_review_status": "BOUNDED_ORIGINAL_REVIEW_COMPLETE",
            "automated_ledger_mutated": False,
            "voice_summary_used": False,
            "forecast_link": None,
        })
    coverage = {
        "source_path": "watchlist/announcements-2026-12-14.json",
        "source_sha256": feed_hash,
        "captured_at_utc": read("watchlist/announcements-2026-12-14.json.acquisition.json")["captured_at_utc"],
        "received_announcement_rows": len(feed),
        "received_distinct_symbols": len({r["symbol"] for r in feed}),
        "received_distinct_sequences": len({r["seq_id"] for r in feed}),
        "selected_original_reviews": len(events),
        "received_rows_not_economically_reviewed_in_this_board": len(feed) - len(events),
        "reviewed_row_fraction_pct": len(events) / len(feed) * 100,
        "selection_method": "Judgmental variety across capacity, customer contracts, operating risk and capital allocation. Not an exhaustive classifier or unbiased sample.",
        "scope": "One retained NSE response for 14 December. Not the complete NSE universe, BSE, all issuer websites or later filings.",
        "subjects": dict(collections.Counter(r["desc"] for r in feed).most_common()),
        "unreviewed_rows_are_not_immaterial": True,
    }
    write("market-event-board.json", {
        "schema": "market-event-board-v1", "assessment_date_ist": "2026-12-14",
        "review_recorded_at_utc": reviewed_at, "coverage": coverage, "events": events,
        "entity_linking_rule": "Exact security and legal-entity evidence. Similar names, industry membership and common mechanisms do not establish ownership, customer or guarantee links.",
        "price_timing_limit": "Six selected disclosures were disseminated after the close. No same-session reaction is established for any selected event. Earlier public knowledge and anticipation have not been reconstructed.",
        "forecast_or_selection_edge_established": False,
    })
    write("question-state-transitions.json", {
        "schema": "append-only-research-transitions-v1", "assessment_date_ist": "2026-12-14",
        "prior_queue": "../intelligence-activation-2026-12-14/next-evidence-queue.json",
        "prior_queue_modified": False,
        "transitions": [
            {"question": "TEGA-CLAIMS-AND-OPERATING-DELEVERAGING", "event": "E02", "before": "Subsidiary event awaiting original review", "after": "TMML tax proceeding identified and issuer-reported set-aside classified", "main_economic_question_closed": False, "disposition_changed": False, "evidence": "tega/event-review.json", "next": "Actual claim terms, cash availability and operating-funded debt roll-forward"},
            {"question": "RATEGAIN-COMPARABLE-CASH-DELIVERY", "event": "E06", "before": "General Updates cue classified low relevance and original unreviewed", "after": "Financing/control disclosure reviewed, corroborating terms already known on 10 December", "main_economic_question_closed": False, "disposition_changed": False, "evidence": "watchlist/rategain-review.json", "next": "Comparable operating contribution, collections and all material cash claims"},
            {"question": "RHI-VESUVIUS-SHARED-EVENT", "event": "Shared parent timeline", "before": "Correlated transaction watches", "after": "Source-linked document, vote, clearance, completion and Indian-offer sequence", "main_economic_question_closed": False, "disposition_changed": False, "evidence": "watchlist/shared-parent-event-tracker.json", "next": "An actual new transaction milestone, with separate terms for each security"},
            {"question": "GESHIP-FINAL-BUYBACK-AND-CASH", "event": "NSE-106886145", "before": "Selected 18 November pass had verified October capital but lacked final program totals and a later cash bridge", "after": "Issuer-reported final purchases, extinguishments and consideration established, with 1,157,464 additional shares cancelled beyond October", "factual_completion_question_closed": True, "main_economic_question_closed": False, "disposition_changed": False, "evidence": "broad_market/prior-linkage.json", "next": "Matched-date incremental buyback cash, fees, net cash/debt, fleet commitments and a refreshed valuation if reopened"},
            {"question": "SEVEN-NAME-PRICE-FOLLOWTHROUGH", "event": "14 December close and horizon display correction", "before": "Nine completed sessions and erroneous 20/60/120 display labels", "after": "Ten completed sessions. Original 63/126/252/756 horizons restored in reporting, with 252 primary", "main_economic_question_closed": False, "disposition_changed": False, "evidence": "performance/horizon-label-correction-2026-12-14.json", "next": "Mature original horizons with eligible corporate-action, dividend and execution treatment"},
        ],
        "routing_correction": "An exchange subject such as General Updates is insufficient to classify economic relevance. Read the original and compare with prior known information before claiming novelty.",
        "no_automated_acceptance_or_frozen_experiment_changes": True,
    })
    print(json.dumps({"events": len(events), "issuers_in_received_response": coverage["received_distinct_symbols"], "unreviewed_rows": coverage["received_rows_not_economically_reviewed_in_this_board"]}))


if __name__ == "__main__":
    main()
