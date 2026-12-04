"""Executable version of benchmarks/tau2_bench_lite/policy.md (rules R1-R4).

Used twice:
  * Block 1 — to detect an INVALID golden answer (a checker bug),
  * Block 3 — to detect agent policy violations in failed runs.

The tools of the environment do NOT enforce R1-reason / R3-refund rules; you must.
"""
from __future__ import annotations

ALLOWED_CANCEL_REASONS = {"no longer needed", "ordered by mistake"}


def check_action(db: dict, name: str, arguments: dict) -> list[str]:
    """Return the sorted list of violated rule ids for ONE write action, evaluated on ``db`` = the state
    *before* the action. Return [] for read/terminal tools or compliant actions.

    Rule ids:
      "R0"  the order does not exist in ``db`` (no other rule is checked then)
      "R1"  cancel_pending_order: order not 'pending' OR reason not exactly one of ALLOWED_CANCEL_REASONS
      "R2"  modify_pending_order_address: order not 'pending'
      "R3"  return_delivered_order_items: order not 'delivered' OR payment_method_id is neither the order's
            ORIGINAL payment method (payment_history[0]; an order with an empty payment_history has no original
            method) nor a gift card ('gift_card_' prefix) that belongs to the order's user
      "R4"  exchange_delivered_order_items: order not 'delivered' OR any new item is not an available variant
            of the SAME product as the old item at the same position, or equals the old item, OR item_ids and
            new_item_ids are empty or of different lengths (positions must pair up one-to-one)
    Each rule id appears at most once.
    """
    orders = db.get("orders", {})
    if name not in {
        "cancel_pending_order",
        "modify_pending_order_address",
        "return_delivered_order_items",
        "exchange_delivered_order_items",
    }:
        return []

    order_id = arguments.get("order_id")
    if order_id not in orders:
        return ["R0"]

    order = orders[order_id]
    violated: set[str] = set()

    if name == "cancel_pending_order":
        if order.get("status") != "pending" or arguments.get("reason") not in ALLOWED_CANCEL_REASONS:
            violated.add("R1")
    elif name == "modify_pending_order_address":
        if order.get("status") != "pending":
            violated.add("R2")
    elif name == "return_delivered_order_items":
        if order.get("status") != "delivered":
            violated.add("R3")
        pm = arguments.get("payment_method_id")
        ph = order.get("payment_history") or []
        orig_pm = ph[0]["payment_method_id"] if ph else None
        user = db.get("users", {}).get(order.get("user_id"), {})
        user_gifts = {k for k in user.get("payment_methods", {}) if k.startswith("gift_card_")}
        if pm != orig_pm and pm not in user_gifts:
            violated.add("R3")
    elif name == "exchange_delivered_order_items":
        if order.get("status") != "delivered":
            violated.add("R4")
        old_ids = arguments.get("item_ids") or []
        new_ids = arguments.get("new_item_ids") or []
        if not old_ids or not new_ids or len(old_ids) != len(new_ids):
            violated.add("R4")
        else:
            order_items = {it["item_id"]: it for it in order.get("items", [])}
            products = db.get("products", {})
            for old_id, new_id in zip(old_ids, new_ids):
                old_item = order_items.get(old_id)
                if old_item is None or new_id == old_id:
                    violated.add("R4")
                    break
                prod = products.get(old_item.get("product_id"), {})
                var = prod.get("variants", {}).get(new_id)
                if var is None or not var.get("available"):
                    violated.add("R4")
                    break

    return sorted(violated)
