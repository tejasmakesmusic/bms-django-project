from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse

from .models import Client, Inventory, Invoice, Sales


class RecordTests(TestCase):
    def test_every_record_saves_and_keeps_its_id(self):
        for record in (
            Client(clientName="Example Foods", state="Bihar"),
            Invoice(number="INV-9"),
            Sales(title="Onions"),
            Inventory(title="Bolts"),
        ):
            record.save()
            first_id = record.uniqueId
            record.save()
            self.assertEqual(record.uniqueId, first_id)
            self.assertTrue(record.slug.endswith(first_id))

    def test_totals_keep_currencies_apart(self):
        invoice = Invoice.objects.create(number="INV-10")
        Sales.objects.create(invoice=invoice, title="A", quantity=2, price=50)
        Sales.objects.create(invoice=invoice, title="B", quantity=1, price=25.5)
        Sales.objects.create(invoice=invoice, title="C", quantity=3, price=10, currency="$")
        self.assertEqual(invoice.totals(), {"₹": 125.5, "$": 30})


class SampleDataTests(TestCase):
    def test_admin_pages_open_with_sample_data(self):
        call_command("load_sample_data", verbosity=0)
        self.client.force_login(get_user_model().objects.create_superuser("tester"))
        self.assertRedirects(self.client.get("/"), reverse("admin:index"))
        for name in ("client", "invoice", "sales", "inventory"):
            self.assertEqual(self.client.get(reverse(f"admin:invoiceapp_{name}_changelist")).status_code, 200)
            self.assertEqual(self.client.get(reverse(f"admin:invoiceapp_{name}_add")).status_code, 200)
        self.assertContains(self.client.get(reverse("admin:invoiceapp_invoice_changelist")), "₹2,440.00")

    def test_sample_data_never_mixes_with_real_data(self):
        Client.objects.create(clientName="Already here")
        with self.assertRaises(CommandError):
            call_command("load_sample_data", verbosity=0)
