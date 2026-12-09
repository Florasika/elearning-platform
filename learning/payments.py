"""Paiement par PayPal (compte PayPal ou carte bancaire Visa / Mastercard), en euros.

Principe de sécurité : on ne croit JAMAIS ce que dit le navigateur ou un appel entrant. Un cours
n'est débloqué que si, en nous adressant directement à PayPal avec nos identifiants secrets, la
commande est bien « COMPLETED » (paiement encaissé), au bon montant, en euros, et qu'elle porte
la référence de NOTRE commande. Une fausse adresse de retour ou un faux « webhook » ne peut donc
rien débloquer : il sert seulement de signal pour aller vérifier.

Les appels réseau sont isolés dans `create_order`, `get_order` et `capture_order`, ce qui permet de
les remplacer dans les tests sans toucher à PayPal.
"""
import base64
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from .models import Order, SubjectPass, Unlock

BASE = {"sandbox": "https://api-m.sandbox.paypal.com", "live": "https://api-m.paypal.com"}
TIMEOUT = 15
CURRENCY = "EUR"
_token = {"value": "", "expires": 0.0}


class PaymentError(Exception):
    """PayPal est injoignable ou a refusé la demande."""


def is_configured():
    return bool(settings.PAYPAL_CLIENT_ID and settings.PAYPAL_CLIENT_SECRET)


def _base():
    return BASE.get(settings.PAYPAL_ENV, BASE["sandbox"])


def _send(req):
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310 (URL fixe ci-dessus)
            return json.loads(resp.read().decode() or "{}")
    except (urllib.error.URLError, ValueError, TimeoutError) as exc:
        raise PaymentError("Le service de paiement ne répond pas. Réessaie dans un instant.") from exc


def _access_token():
    if _token["value"] and time.time() < _token["expires"]:
        return _token["value"]
    creds = base64.b64encode(f"{settings.PAYPAL_CLIENT_ID}:{settings.PAYPAL_CLIENT_SECRET}".encode()).decode()
    req = urllib.request.Request(
        _base() + "/v1/oauth2/token", data=urllib.parse.urlencode({"grant_type": "client_credentials"}).encode(),
        method="POST", headers={"Authorization": f"Basic {creds}", "Content-Type": "application/x-www-form-urlencoded"})
    data = _send(req)
    try:
        _token["value"] = data["access_token"]
        _token["expires"] = time.time() + int(data.get("expires_in", 300)) - 60
    except (KeyError, TypeError, ValueError) as exc:
        raise PaymentError("Réponse inattendue du service de paiement.") from exc
    return _token["value"]


def _call(method, path, body=None, request_id=None):
    headers = {"Authorization": f"Bearer {_access_token()}", "Content-Type": "application/json"}
    if request_id:
        headers["PayPal-Request-Id"] = request_id  # évite un double paiement si l'appel est rejoué
    data = json.dumps(body).encode() if body is not None else None
    return _send(urllib.request.Request(_base() + path, data=data, method=method, headers=headers))


def _normalise(data):
    """Ne garde de la réponse PayPal que ce dont on a besoin pour décider."""
    try:
        unit = data["purchase_units"][0]
        done = [c for c in (unit.get("payments") or {}).get("captures") or [] if c.get("status") == "COMPLETED"]
        money = done[0]["amount"] if done else unit["amount"]
        return {"status": str(data["status"]), "captured": bool(done), "custom_id": str(unit.get("custom_id", "")),
                "currency": money["currency_code"], "amount": Decimal(str(money["value"]))}
    except (KeyError, IndexError, TypeError, InvalidOperation) as exc:
        raise PaymentError("Réponse inattendue du service de paiement.") from exc


def create_order(order, return_url, cancel_url):
    """Crée la commande chez PayPal. Retourne (identifiant, lien où envoyer le client)."""
    data = _call("POST", "/v2/checkout/orders", {
        "intent": "CAPTURE",
        "purchase_units": [{
            "reference_id": order.reference,
            "custom_id": order.reference,
            "description": (f"Pack {order.subject.name} (tous les cours)" if order.is_pack
                            else f"{order.course.subject.name} - cours {order.course.number}"),
            "amount": {"currency_code": CURRENCY, "value": f"{order.amount:.2f}"},
        }],
        "payment_source": {"paypal": {"experience_context": {
            "brand_name": "Data & Dev", "locale": "fr-FR", "user_action": "PAY_NOW",
            "payment_method_preference": "IMMEDIATE_PAYMENT_REQUIRED", "shipping_preference": "NO_SHIPPING",
            "return_url": return_url, "cancel_url": cancel_url,
        }}},
    }, request_id=order.reference)
    try:
        link = next(l["href"] for l in data["links"] if l.get("rel") in ("payer-action", "approve"))
        return str(data["id"]), link
    except (KeyError, StopIteration, TypeError) as exc:
        raise PaymentError("Réponse inattendue du service de paiement.") from exc


def get_order(provider_id):
    return _normalise(_call("GET", f"/v2/checkout/orders/{urllib.parse.quote(provider_id, safe='')}"))


def capture_order(provider_id, request_id):
    """Encaisse une commande que le client vient d'approuver chez PayPal."""
    return _normalise(_call("POST", f"/v2/checkout/orders/{urllib.parse.quote(provider_id, safe='')}/capture",
                            {}, request_id=request_id))


def start_checkout(order):
    site = settings.SITE_URL.rstrip("/")
    return_url = site + reverse("payment_return") + f"?order={order.reference}"
    cancel_url = site + reverse("payment_page", args=[order.reference])
    order.provider_id, order.provider_url = create_order(order, return_url, cancel_url)
    order.save(update_fields=["provider_id", "provider_url"])


def _is_paid(order, info):
    return (info["status"] == "COMPLETED" and info["captured"] and info["currency"] == CURRENCY
            and info["amount"] >= order.amount and info["custom_id"] == order.reference)


def settle(order):
    """Vérifie la commande auprès de PayPal, l'encaisse si le client l'a approuvée, et débloque le
    cours si elle est payée. Peut être appelée plusieurs fois (retour du client ET webhook) sans
    effet double. Retourne le statut final de la commande."""
    if order.status == Order.PAID or not order.provider_id:
        return order.status
    info = get_order(order.provider_id)
    if info["status"] == "APPROVED":
        try:
            info = capture_order(order.provider_id, order.reference)
        except PaymentError:
            info = get_order(order.provider_id)  # déjà encaissée entre-temps ? on relit l'état
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status == Order.PAID:
            return order.status
        if _is_paid(order, info):
            order.status, order.paid_at = Order.PAID, timezone.now()
            order.save(update_fields=["status", "paid_at"])
            note = {"payment_note": f"PayPal {order.provider_id} ({order.reference})"}
            if order.is_pack:
                SubjectPass.objects.get_or_create(user=order.user, subject=order.subject, defaults=note)
            else:
                Unlock.objects.get_or_create(user=order.user, course=order.course, defaults=note)
        elif info["status"] == "VOIDED":
            order.status = Order.FAILED
            order.save(update_fields=["status"])
    return order.status
