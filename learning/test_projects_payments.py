import json
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from . import grading, payments
from .models import Course, Order, Project, SubjectPass, Submission, Unlock

User = get_user_model()
PW = "Zx-9fT!kq2mW-ok"


def notebook(code="", output="", error=False):
    """Fabrique un notebook minimal : une cellule de code avec sa sortie."""
    outputs = []
    if output:
        outputs.append({"output_type": "stream", "name": "stdout", "text": [output]})
    if error:
        outputs.append({"output_type": "error", "ename": "KeyError", "evalue": "x", "traceback": []})
    return json.dumps({"nbformat": 4, "cells": [
        {"cell_type": "code", "source": code.splitlines(True), "outputs": outputs, "execution_count": 1}]})


GOOD = notebook(
    'import pandas as pd\nv = pd.read_csv("ventes.csv")\nprint(v.groupby("produit")["montant"].sum())\nv.describe()',
    "Haricot 96 750\nMaïs 129200\nRiz 184,500\n")


class GradingTests(TestCase):
    checks = [
        {"type": "call", "name": "read_csv", "label": "a"},
        {"type": "call", "name": ["duplicated", "drop_duplicates"], "label": "b"},
        {"type": "output", "contains": "184500", "label": "c"},
    ]

    def test_separators_are_ignored_in_outputs(self):
        ok, res = grading.grade_notebook(
            notebook("pd.read_csv('a'); df.drop_duplicates()", "184 500"), self.checks)
        self.assertTrue(ok, res)

    def test_a_name_in_a_comment_or_string_does_not_count(self):
        raw = notebook('# pd.read_csv("x")\ns = "df.drop_duplicates()"', "184500")
        ok, res = grading.grade_notebook(raw, self.checks)
        self.assertFalse(ok)
        self.assertEqual([r["ok"] for r in res], [False, False, True, True])

    def test_wrong_value_fails(self):
        ok, _ = grading.grade_notebook(notebook("pd.read_csv('a'); df.duplicated()", "999"), self.checks)
        self.assertFalse(ok)

    def test_error_cell_always_fails(self):
        raw = notebook("pd.read_csv('a'); df.duplicated()", "184500", error=True)
        ok, res = grading.grade_notebook(raw, self.checks)
        self.assertFalse(ok)
        self.assertFalse(res[-1]["ok"])

    def test_magics_and_broken_cells_do_not_crash(self):
        raw = notebook("%matplotlib inline\n!pip install x\npd.read_csv('a')\ndf.duplicated()", "184500")
        self.assertTrue(grading.grade_notebook(raw, self.checks)[0])
        self.assertFalse(grading.grade_notebook(notebook("def (:", "184500"), self.checks)[0])

    def test_not_a_notebook(self):
        for junk in ("", "pas du json", "[]", '{"cells": 3}'):
            with self.assertRaises(grading.NotebookError):
                grading.grade_notebook(junk, self.checks)


class ProjectFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ama", password=PW)
        self.client.force_login(self.user)
        # cours 6 = « Python et pandas » (branche data), deux projets corrigés sur un fichier CSV
        course = Course.objects.get(subject__slug="python", number=6)
        Unlock.objects.create(user=self.user, course=course)
        self.p1, self.p2 = course.projects.all()

    def send(self, project, raw=None, name="rendu.ipynb", **extra):
        data = dict(extra)
        if raw is not None:
            data["notebook"] = SimpleUploadedFile(name, raw.encode())
        return self.client.post(reverse("project", args=[project.pk]), data)

    def test_second_project_is_locked_until_first_is_passed(self):
        self.assertRedirects(self.client.get(reverse("project", args=[self.p2.pk])),
                             Course.objects.get(pk=self.p1.course_id).get_absolute_url())

    def test_failed_then_passed_unlocks_next_project(self):
        r = self.send(self.p1, notebook("pd.read_csv('a')", "1"))
        self.assertRedirects(r, reverse("project", args=[self.p1.pk]))
        self.assertEqual(Submission.objects.get().status, Submission.FAILED)
        self.assertEqual(self.client.get(reverse("project", args=[self.p2.pk])).status_code, 302)

        self.send(self.p1, GOOD)
        self.assertEqual(Submission.objects.filter(status=Submission.PASSED).count(), 1)
        self.assertEqual(self.client.get(reverse("project", args=[self.p2.pk])).status_code, 200)
        page = self.client.get(reverse("project", args=[self.p1.pk])).content.decode()
        self.assertIn("Projet suivant", page)

    def test_feedback_is_shown_without_revealing_expected_values(self):
        self.send(self.p1, notebook("pd.read_csv('a')", "1"))
        page = self.client.get(reverse("project", args=[self.p1.pk])).content.decode()
        self.assertIn("Tu regroupes les ventes avec groupby", page)
        self.assertNotIn("184500", page.split("Vérifications du dernier rendu")[1])

    def test_rejects_wrong_extension_bad_json_and_big_files(self):
        self.assertEqual(self.send(self.p1, GOOD, name="x.py").status_code, 400)
        self.assertEqual(self.send(self.p1, "pas du json").status_code, 400)
        with override_settings(MAX_NOTEBOOK_BYTES=100):
            self.assertEqual(self.send(self.p1, GOOD).status_code, 400)
        self.assertEqual(self.send(self.p1).status_code, 400)  # rien envoyé
        self.assertFalse(Submission.objects.exists())

    def test_manual_project_waits_for_the_trainer(self):
        manual = Project.objects.filter(course__subject__slug="sql", course__number=1).first()
        self.assertFalse(manual.is_auto)
        self.send(manual, note="https://example.com/mon-travail")
        sub = Submission.objects.get()
        self.assertEqual(sub.status, Submission.PENDING)
        # le projet suivant reste fermé tant que le formateur n'a pas validé
        second = manual.course.projects.all()[1]
        self.assertEqual(self.client.get(reverse("project", args=[second.pk])).status_code, 302)
        sub.status = Submission.PASSED
        sub.save()
        self.assertEqual(self.client.get(reverse("project", args=[second.pk])).status_code, 200)

    def test_submissions_are_rate_limited(self):
        with override_settings(SUBMISSIONS_MAX_PER_HOUR=2):
            for _ in range(3):
                self.send(self.p1, notebook("x=1", "1"))
        self.assertEqual(Submission.objects.count(), 2)

    def test_paid_course_projects_need_the_unlock(self):
        paid = Course.objects.get(subject__slug="python", number=3)
        project = paid.projects.first()
        self.assertEqual(self.client.get(reverse("project", args=[project.pk])).status_code, 403)
        self.assertEqual(self.send(project, GOOD).status_code, 403)
        self.assertFalse(Submission.objects.exists())

    def test_other_users_cannot_see_my_feedback(self):
        self.send(self.p1, GOOD)
        self.client.force_login(User.objects.create_user("kofi", password=PW))
        page = self.client.get(reverse("project", args=[self.p1.pk])).content.decode()
        self.assertNotIn("Vérifications du dernier rendu", page)

    def test_dataset_files_exist_and_match_the_checks(self):
        import csv
        from django.conf import settings
        base = settings.BASE_DIR / "static" / "datasets"
        totals = {}
        for row in csv.DictReader(open(base / "ventes.csv", encoding="utf-8")):
            totals[row["produit"]] = totals.get(row["produit"], 0) + int(row["montant"])
        self.assertEqual(totals, {"Riz": 184500, "Maïs": 129200, "Haricot": 96750})
        clients = list(csv.DictReader(open(base / "clients_sales.csv", encoding="utf-8")))
        self.assertEqual(len({r["id_client"] for r in clients}), 37)


def paypal_info(status="COMPLETED", captured=True, amount="9.00", currency="EUR", custom_id=None):
    return {"status": status, "captured": captured, "currency": currency,
            "amount": Decimal(amount), "custom_id": custom_id or ""}


@override_settings(PAYPAL_CLIENT_ID="id_test", PAYPAL_CLIENT_SECRET="secret_test", SITE_URL="https://exemple.tg")
class PaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def setUp(self):
        self.user = User.objects.create_user("ama", password=PW)
        self.client.force_login(self.user)
        self.course = Course.objects.get(subject__slug="python", number=3)
        self.pay_url = reverse("checkout", args=["python", 3])

    def checkout(self):
        with mock.patch.object(payments, "create_order", return_value=("PP777", "https://paypal.example/pay/PP777")) as m:
            r = self.client.post(self.pay_url)
        return r, m

    def info(self, **kw):
        """Réponse simulée de PayPal pour la commande en cours (avec sa référence)."""
        kw.setdefault("custom_id", Order.objects.get().reference)
        return paypal_info(**kw)

    def test_prices_are_in_euros_and_rise_with_the_course_number(self):
        prices = [Course.objects.get(subject__slug="python", number=n).price_eur for n in (3, 4, 5)]
        self.assertEqual(prices, [Decimal("9.00"), Decimal("12.00"), Decimal("15.00")])
        self.course.price = Decimal("7.50")
        self.assertEqual(self.course.price_eur, Decimal("7.50"))

    def test_unpaid_user_is_blocked_and_sees_the_pack_price(self):
        r = self.client.get(self.course.get_absolute_url())
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "50", status_code=403)
        self.assertContains(r, "€", status_code=403)
        self.assertContains(r, "Payer et tout débloquer", status_code=403)

    def test_checkout_creates_a_pending_order_but_does_not_unlock(self):
        r, m = self.checkout()
        order = Order.objects.get()
        self.assertRedirects(r, reverse("payment_page", args=[order.reference]))
        self.assertEqual((order.status, order.amount, order.provider_id), ("pending", Decimal("9.00"), "PP777"))
        self.assertEqual(m.call_args.args[1], "https://exemple.tg/paiement/retour/?order=" + order.reference)
        self.assertEqual(m.call_args.args[2], "https://exemple.tg/paiement/" + order.reference + "/")
        self.assertFalse(Unlock.objects.exists())
        self.assertEqual(self.client.get(self.course.get_absolute_url()).status_code, 403)
        self.assertContains(self.client.get(r.url), "https://paypal.example/pay/PP777")

    def test_second_checkout_reuses_the_pending_order(self):
        self.checkout()
        with mock.patch.object(payments, "create_order") as m:
            self.client.post(self.pay_url)
        m.assert_not_called()
        self.assertEqual(Order.objects.count(), 1)

    def test_return_after_approval_captures_and_unlocks(self):
        self.checkout()
        order = Order.objects.get()
        approved = self.info(status="APPROVED", captured=False)
        done = self.info()
        with mock.patch.object(payments, "get_order", return_value=approved), \
                mock.patch.object(payments, "capture_order", return_value=done) as cap:
            r = self.client.get(reverse("payment_return"), {"order": order.reference})
        cap.assert_called_once_with("PP777", order.reference)
        self.assertRedirects(r, self.course.get_absolute_url(), fetch_redirect_response=False)
        order.refresh_from_db()
        self.assertEqual(order.status, "paid")
        self.assertTrue(Unlock.objects.filter(user=self.user, course=self.course).exists())
        self.assertEqual(self.client.get(self.course.get_absolute_url()).status_code, 200)

    def test_return_without_approval_does_not_unlock(self):
        self.checkout()
        order = Order.objects.get()
        for status in ("CREATED", "PAYER_ACTION_REQUIRED"):
            with mock.patch.object(payments, "get_order", return_value=self.info(status=status, captured=False)), \
                    mock.patch.object(payments, "capture_order") as cap:
                self.client.get(reverse("payment_return"), {"order": order.reference})
            cap.assert_not_called()
        self.assertFalse(Unlock.objects.exists())
        order.refresh_from_db()
        self.assertEqual(order.status, "pending")

    def test_approved_but_capture_refused_does_not_unlock(self):
        self.checkout()
        order = Order.objects.get()
        with mock.patch.object(payments, "get_order", return_value=self.info(status="APPROVED", captured=False)), \
                mock.patch.object(payments, "capture_order", side_effect=payments.PaymentError("refusé")):
            self.client.get(reverse("payment_return"), {"order": order.reference})
        self.assertFalse(Unlock.objects.exists())

    def test_wrong_amount_currency_or_reference_does_not_unlock(self):
        self.checkout()
        order = Order.objects.get()
        bad = [self.info(amount="1.00"), self.info(currency="USD"), self.info(custom_id="autre-commande"),
               self.info(captured=False)]
        for info in bad:
            with mock.patch.object(payments, "get_order", return_value=info):
                self.client.get(reverse("payment_return"), {"order": order.reference})
        self.assertFalse(Unlock.objects.exists())

    def test_voided_order_is_marked_failed(self):
        self.checkout()
        order = Order.objects.get()
        with mock.patch.object(payments, "get_order", return_value=self.info(status="VOIDED", captured=False)):
            self.client.get(reverse("payment_return"), {"order": order.reference})
        order.refresh_from_db()
        self.assertEqual(order.status, "failed")
        self.assertFalse(Unlock.objects.exists())

    def test_cannot_use_someone_elses_order(self):
        self.checkout()
        order = Order.objects.get()
        self.client.force_login(User.objects.create_user("kofi", password=PW))
        with mock.patch.object(payments, "get_order", return_value=self.info()):
            r = self.client.get(reverse("payment_return"), {"order": order.reference})
        self.assertEqual(r.status_code, 404)
        self.assertFalse(Unlock.objects.exists())

    def test_webhook_only_unlocks_after_paypal_confirms(self):
        self.checkout()
        body = json.dumps({"event_type": "CHECKOUT.ORDER.APPROVED", "resource": {"id": "PP777"}})
        with mock.patch.object(payments, "get_order", return_value=self.info(status="CREATED", captured=False)):
            r = self.client.post(reverse("payment_webhook"), body, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Unlock.objects.exists())
        # le client a approuvé puis fermé son navigateur : le webhook encaisse à sa place
        with mock.patch.object(payments, "get_order", return_value=self.info(status="APPROVED", captured=False)), \
                mock.patch.object(payments, "capture_order", return_value=self.info()):
            self.client.post(reverse("payment_webhook"), body, content_type="application/json")
        self.assertEqual(Unlock.objects.count(), 1)

    def test_capture_webhook_finds_the_order_through_related_ids(self):
        self.checkout()
        body = json.dumps({"event_type": "PAYMENT.CAPTURE.COMPLETED", "resource": {
            "id": "CAP1", "supplementary_data": {"related_ids": {"order_id": "PP777"}}}})
        with mock.patch.object(payments, "get_order", return_value=self.info()):
            self.client.post(reverse("payment_webhook"), body, content_type="application/json")
        self.assertEqual(Unlock.objects.count(), 1)

    def test_webhook_is_idempotent_and_ignores_junk(self):
        self.checkout()
        body = json.dumps({"event_type": "CHECKOUT.ORDER.APPROVED", "resource": {"id": "PP777"}})
        with mock.patch.object(payments, "get_order", return_value=self.info()):
            for _ in range(2):
                self.client.post(reverse("payment_webhook"), body, content_type="application/json")
        self.assertEqual(Unlock.objects.count(), 1)
        post = lambda b: self.client.post(reverse("payment_webhook"), b, content_type="application/json")
        self.assertEqual(post("pas du json").status_code, 400)
        self.assertEqual(post(json.dumps([1, 2])).status_code, 200)
        self.assertEqual(post(json.dumps({"resource": "x"})).status_code, 200)
        self.assertEqual(post(json.dumps({"resource": {"id": "inconnu"}})).status_code, 200)

    def test_webhook_needs_post_and_no_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("payment_webhook")).status_code, 405)

    def test_provider_down_shows_a_message_and_leaves_course_locked(self):
        with mock.patch.object(payments, "create_order", side_effect=payments.PaymentError("Service indisponible")):
            r = self.client.post(self.pay_url, follow=True)
        self.assertContains(r, "Service indisponible")
        self.assertFalse(Unlock.objects.exists())

    def test_free_course_needs_no_payment(self):
        r = self.client.post(reverse("checkout", args=["python", 1]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(Order.objects.exists())

    @override_settings(PAYPAL_CLIENT_ID="", PAYPAL_CLIENT_SECRET="")
    def test_without_keys_we_fall_back_to_manual_unlock(self):
        r = self.client.get(self.course.get_absolute_url())
        self.assertNotContains(r, "Payer et débloquer", status_code=403)
        self.assertContains(r, "Discord", status_code=403)
        self.client.post(self.pay_url)
        self.assertFalse(Order.objects.exists())

    def test_manual_unlock_still_works(self):
        Unlock.objects.create(user=self.user, course=self.course)
        self.assertEqual(self.client.get(self.course.get_absolute_url()).status_code, 200)

    def test_checkout_requires_post_and_login(self):
        self.assertEqual(self.client.get(self.pay_url).status_code, 405)
        self.client.logout()
        self.assertEqual(self.client.post(self.pay_url).status_code, 302)

    def test_payment_pages_respect_the_csp_rules(self):
        self.checkout()
        order = Order.objects.get()
        html = self.client.get(reverse("payment_page", args=[order.reference])).content.decode()
        self.assertNotIn('style="', html)
        self.assertNotIn("<form", html.split('class="panel pay"')[1].split("</section>")[0])  # lien, pas de formulaire vers l'extérieur

    def test_api_requests_are_built_as_paypal_expects(self):
        """On vérifie la forme de la demande envoyée à PayPal sans rien envoyer."""
        self.checkout()
        order = Order.objects.get()
        sent = {}

        def fake_call(method, path, body=None, request_id=None):
            sent.update(method=method, path=path, body=body, request_id=request_id)
            return {"id": "PP9", "links": [{"rel": "self", "href": "x"}, {"rel": "payer-action", "href": "https://p/y"}]}

        with mock.patch.object(payments, "_call", fake_call):
            self.assertEqual(payments.create_order(order, "https://r", "https://c"), ("PP9", "https://p/y"))
        unit = sent["body"]["purchase_units"][0]
        self.assertEqual((sent["method"], sent["path"]), ("POST", "/v2/checkout/orders"))
        self.assertEqual(sent["body"]["intent"], "CAPTURE")
        self.assertEqual(unit["amount"], {"currency_code": "EUR", "value": "9.00"})
        self.assertEqual(unit["custom_id"], order.reference)
        ctx = sent["body"]["payment_source"]["paypal"]["experience_context"]
        self.assertEqual((ctx["return_url"], ctx["cancel_url"], ctx["user_action"]), ("https://r", "https://c", "PAY_NOW"))
        self.assertEqual(sent["request_id"], order.reference)

    def test_paypal_response_is_reduced_to_what_matters(self):
        raw = {"status": "COMPLETED", "purchase_units": [{"custom_id": "ref1", "amount": {"currency_code": "EUR", "value": "9.00"},
               "payments": {"captures": [{"status": "COMPLETED", "amount": {"currency_code": "EUR", "value": "9.00"}}]}}]}
        self.assertEqual(payments._normalise(raw), {"status": "COMPLETED", "captured": True, "custom_id": "ref1",
                                                     "currency": "EUR", "amount": Decimal("9.00")})
        with self.assertRaises(payments.PaymentError):
            payments._normalise({"status": "COMPLETED"})


class PagesStyleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def test_every_learning_page_uses_the_theme_without_inline_style(self):
        user = User.objects.create_user("ama", password=PW)
        self.client.force_login(user)
        course = Course.objects.get(subject__slug="python", number=1)
        urls = [reverse("subject", args=["python"]), course.get_absolute_url(),
                course.lessons.first().get_absolute_url(), reverse("quiz", args=["python", 1]),
                course.projects.first().get_absolute_url()]
        for url in urls:
            html = self.client.get(url).content.decode()
            self.assertIn("css/course.css", html, url)
            self.assertNotIn('style="', html, url)
            # aucun script écrit dans la page (la CSP les bloque) ; un fichier externe est permis
            self.assertNotRegex(html, r"<script(?![^>]*\bsrc=)", url)


@override_settings(PAYPAL_CLIENT_ID="id_test", PAYPAL_CLIENT_SECRET="secret_test", SITE_URL="https://exemple.tg")
class PackTests(TestCase):
    """Un seul paiement débloque tous les cours payants d'un sujet."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def setUp(self):
        self.user = User.objects.create_user("ama", password=PW)
        self.client.force_login(self.user)
        self.course = Course.objects.get(subject__slug="python", number=3)
        self.subject = self.course.subject
        self.pack_url = reverse("checkout_pack", args=["python"])

    def start(self):
        with mock.patch.object(payments, "create_order", return_value=("PK1", "https://paypal.example/pay/PK1")) as m:
            r = self.client.post(self.pack_url)
        return r, m

    def test_pack_price_is_50_euros_by_default_and_editable(self):
        self.assertEqual(self.subject.pack_price_eur, Decimal("50.00"))
        self.subject.pack_price = Decimal("40.00")
        self.assertEqual(self.subject.pack_price_eur, Decimal("40.00"))

    def test_pack_checkout_creates_a_pack_order(self):
        r, m = self.start()
        order = Order.objects.get()
        self.assertTrue(order.is_pack)
        self.assertEqual((order.course, order.subject, order.amount), (None, self.subject, Decimal("50.00")))
        self.assertRedirects(r, reverse("payment_page", args=[order.reference]))
        self.assertContains(self.client.get(r.url), "Pack Python")
        self.assertEqual(self.client.get(self.course.get_absolute_url()).status_code, 403)

    def test_paid_pack_unlocks_every_paid_course_even_new_ones(self):
        self.start()
        order = Order.objects.get()
        done = paypal_info(custom_id=order.reference, amount=Decimal("50.00"))
        with mock.patch.object(payments, "get_order", return_value=done):
            r = self.client.get(reverse("payment_return"), {"order": order.reference})
        self.assertRedirects(r, self.subject.get_absolute_url(), fetch_redirect_response=False)
        for n in range(3, 11):
            self.assertEqual(self.client.get(reverse("course", args=["python", n])).status_code, 200, n)
        self.assertEqual(Unlock.objects.count(), 0)
        new = Course.objects.create(subject=self.subject, number=11, title="Cours ajouté plus tard")
        self.assertTrue(new.user_can_access(self.user))
        sql = Course.objects.get(subject__slug="sql", number=3)
        self.assertFalse(sql.user_can_access(self.user))  # le pack ne vaut que pour son sujet

    def test_underpaid_pack_is_not_unlocked(self):
        self.start()
        order = Order.objects.get()
        short = paypal_info(custom_id=order.reference, amount=Decimal("15.00"))
        with mock.patch.object(payments, "get_order", return_value=short):
            self.client.get(reverse("payment_return"), {"order": order.reference})
        self.assertFalse(SubjectPass.objects.exists())

    def test_subject_page_offers_the_pack_then_confirms_it(self):
        page = reverse("subject", args=["python"])
        self.assertContains(self.client.get(page), "Tout Python en un seul paiement")
        SubjectPass.objects.create(user=self.user, subject=self.subject)
        self.assertContains(self.client.get(page), "Pack Python débloqué")
        self.assertEqual(self.client.post(self.pack_url).status_code, 302)  # déjà acheté : pas de nouvelle commande
        self.assertFalse(Order.objects.exists())
