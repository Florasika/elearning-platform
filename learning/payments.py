"""Paiement par FedaPay (Mobile Money : T-Money, Moov Money…).

Principe de sécurité : on ne croit JAMAIS ce que dit le navigateur ou un appel entrant. Un cours
n'est débloqué que si, en nous adressant directement à FedaPay avec notre clé secrète, la
transaction est bien « approved » et que le montant correspond à la commande. Un faux
« webhook » ou une fausse adresse de retour ne peut donc rien débloquer.

Les appels réseau sont isolés dans `create_transaction` et `fetch_transaction`, ce qui permet de
les remplacer dans les tests sans toucher à FedaPay.
"""
import json
import urllib.error
import urllib.request

from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from .models import Order, Unlock

API = {"sandbox": "https://sandbox-api.fedapay.com/v1", "live": "https://api.fedapay.com/v1"}
TIMEOUT = 15


class PaymentError(Exception):
    """Le fournisseur de paiement est injoignable ou a refusé la demande."""


def is_configured():
    return bool(settings.FEDAPAY_SECRET_KEY)


def _call(method, path, body=None):
    base = API.get(settings.FEDAPAY_ENV, API["sandbox"])
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method, headers={
        "Authorization": f"Bearer {settings.FEDAPAY_SECRET_KEY}",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310 (URL fixe ci-dessus)
            return json.loads(resp.read().decode())
    except (urllib.error.URLError, ValueError, TimeoutError) as exc:
        raise PaymentError("Le service de paiement ne répond pas. Réessaie dans un instant.") from exc


def _unwrap(payload):
    """FedaPay renvoie l'objet seul ou rangé sous une clé « v1/transaction » : on gère les deux."""
    if isinstance(payload, dict):
        for key in ("v1/transaction", "transaction"):
            if isinstance(payload.get(key), dict):
                return payload[key]
    return payload


def create_transaction(order, callback_url):
    """Crée la transaction chez FedaPay. Retourne (identifiant, lien de paiement)."""
    created = _unwrap(_call("POST", "/transactions", {
        "description": f"{order.course.subject.name} – cours {order.course.number}",
        "amount": order.amount,
        "currency": {"iso": "XOF"},
        "callback_url": callback_url,
        "custom_metadata": {"order": order.reference},
    }))
    try:
        provider_id = str(created["id"])
        token = _call("POST", f"/transactions/{provider_id}/token")
        return provider_id, token["url"]
    except (KeyError, TypeError) as exc:
        raise PaymentError("Réponse inattendue du service de paiement.") from exc


def fetch_transaction(provider_id):
    """Interroge FedaPay. Retourne {"status": ..., "amount": ...}."""
    data = _unwrap(_call("GET", f"/transactions/{provider_id}"))
    try:
        return {"status": str(data["status"]), "amount": int(data["amount"])}
    except (KeyError, TypeError, ValueError) as exc:
        raise PaymentError("Réponse inattendue du service de paiement.") from exc


def start_checkout(order):
    callback = settings.SITE_URL.rstrip("/") + reverse("payment_return") + f"?order={order.reference}"
    order.provider_id, order.provider_url = create_transaction(order, callback)
    order.save(update_fields=["provider_id", "provider_url"])


def settle(order):
    """Vérifie la commande auprès de FedaPay et débloque le cours si elle est payée.

    Peut être appelée plusieurs fois (retour du client ET webhook) sans effet double.
    Retourne le statut final de la commande.
    """
    if order.status == Order.PAID or not order.provider_id:
        return order.status
    info = fetch_transaction(order.provider_id)
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status == Order.PAID:
            return order.status
        if info["status"] == "approved" and info["amount"] >= order.amount:
            order.status, order.paid_at = Order.PAID, timezone.now()
            order.save(update_fields=["status", "paid_at"])
            Unlock.objects.get_or_create(
                user=order.user, course=order.course,
                defaults={"payment_note": f"FedaPay #{order.provider_id} ({order.reference})"})
        elif info["status"] in ("declined", "canceled", "cancelled", "refunded", "transferred_failed"):
            order.status = Order.FAILED
            order.save(update_fields=["status"])
    return order.status
