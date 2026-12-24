from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from invoiceapp.models import Client, Inventory, Invoice, Sales

CLIENTS = [
    ("Example Fresh Foods", "New Delhi", "accounts@freshfoods.example"),
    ("Sample Tools and Parts", "Haryana", "billing@sampletools.example"),
    ("Demo Kitchen", "UP", "hello@demokitchen.example"),
]

# title, category, stock, price in rupees
STOCK = [
    ("Onions, 10 kg sack", "Vegetables", 40, 320),
    ("Tomatoes, 5 kg crate", "Vegetables", 25, 210),
    ("Steel bolts, box of 100", "Industrial", 60, 450),
    ("Work gloves, pair", "Industrial", 120, 95),
]

# number, client, status, terms in days, days until due, lines as (stock item, quantity)
INVOICES = [
    ("INV-001", 0, "PAID", 14, -20, [(0, 5), (1, 4)]),
    ("INV-002", 1, "OVERDUE", 30, -6, [(2, 10), (3, 24)]),
    ("INV-003", 2, "EMAIL_SENT", 14, 5, [(1, 3)]),
    ("INV-004", 0, "CURRENT", 30, 22, [(0, 12)]),
]


class Command(BaseCommand):
    help = "Add a few invented clients, invoices and stock items to an empty database."

    @transaction.atomic
    def handle(self, *args, **options):
        if any(model.objects.exists() for model in (Client, Invoice, Sales, Inventory)):
            raise CommandError("There is already data here, so nothing was added.")

        clients = [
            Client.objects.create(clientName=name, state=state, emailAddress=email)
            for name, state, email in CLIENTS
        ]
        for title, category, quantity, price in STOCK:
            Inventory.objects.create(title=title, Category=category, quantity=quantity, price=price)

        today = timezone.localdate()
        for number, client, status, terms, due_in, lines in INVOICES:
            invoice = Invoice.objects.create(
                number=number,
                client=clients[client],
                status=status,
                paymentTerms=f"{terms} days",
                dueDate=today + timedelta(days=due_in),
            )
            for item, quantity in lines:
                title, category, _, price = STOCK[item]
                Sales.objects.create(
                    invoice=invoice, title=title, Category=category, quantity=quantity, price=price
                )

        self.stdout.write(self.style.SUCCESS("Added 3 clients, 4 invoices and 4 stock items."))
