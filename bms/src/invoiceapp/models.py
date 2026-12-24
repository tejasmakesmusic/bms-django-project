from uuid import uuid4

from django.db import models
from django.utils import timezone
from django.utils.text import slugify

CURRENCIES = [("₹", "INR"), ("$", "USD")]
CATEGORIES = [("Vegetables", "Vegetables"), ("Industrial", "Industrial")]


class Record(models.Model):
    """Gives every record a short ID, a web-friendly name and timestamps."""

    uniqueId = models.CharField(max_length=100, null=True, blank=True, editable=False)
    slug = models.SlugField(max_length=500, unique=True, null=True, blank=True, editable=False)
    date_created = models.DateTimeField(null=True, blank=True, editable=False)
    last_updated = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        abstract = True

    def slug_text(self):
        raise NotImplementedError

    def save(self, *args, **kwargs):
        now = timezone.now()
        self.date_created = self.date_created or now
        self.last_updated = now
        self.uniqueId = self.uniqueId or uuid4().hex[:12]
        self.slug = slugify(f"{self.slug_text()} {self.uniqueId}")
        super().save(*args, **kwargs)


class Client(Record):
    STATES = [
        ("New Delhi", "New Delhi"),
        ("Haryana", "Haryana"),
        ("Bihar", "Bihar"),
        ("UP", "Uttar Pradesh"),
    ]

    clientName = models.CharField("name", max_length=200, null=True)
    addressLine1 = models.CharField("address", max_length=200, null=True, blank=True)
    state = models.CharField(choices=STATES, max_length=100, blank=True)
    postalCode = models.CharField("postal code", max_length=10, null=True, blank=True)
    phoneNumber = models.CharField("phone", max_length=100, null=True, blank=True)
    emailAddress = models.EmailField("email", max_length=100, null=True, blank=True)
    gstnumber = models.CharField("GST number", max_length=100, null=True, blank=True)

    def __str__(self):
        return self.clientName or f"Client {self.uniqueId}"

    def slug_text(self):
        return f"{self.clientName} {self.state}"


class Invoice(Record):
    TERMS = [("14 days", "14 days"), ("30 days", "30 days"), ("60 days", "60 days")]
    STATUS = [
        ("CURRENT", "Current"),
        ("EMAIL_SENT", "Email sent"),
        ("OVERDUE", "Overdue"),
        ("PAID", "Paid"),
    ]

    title = models.CharField(max_length=100, null=True, blank=True)
    number = models.CharField(max_length=100, null=True)
    dueDate = models.DateField("due date", null=True, blank=True)
    paymentTerms = models.CharField("payment terms", choices=TERMS, default="14 days", max_length=100)
    status = models.CharField(choices=STATUS, default="CURRENT", max_length=100)
    notes = models.TextField(null=True, blank=True)
    client = models.ForeignKey(Client, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.number or f"Invoice {self.uniqueId}"

    def slug_text(self):
        return self.number

    def totals(self):
        """Total per currency, for example {"₹": 1200.0}. Currencies are never added together."""
        totals = {}
        for line in self.sales_set.all():
            totals[line.currency] = totals.get(line.currency, 0) + line.amount
        return totals


class Item(Record):
    title = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True, blank=True)
    quantity = models.FloatField(null=True, blank=True)
    price = models.FloatField(null=True, blank=True)
    currency = models.CharField(choices=CURRENCIES, default="₹", max_length=100)
    Category = models.CharField("category", choices=CATEGORIES, max_length=100, blank=True)
    invoice = models.ForeignKey(Invoice, null=True, blank=True, on_delete=models.CASCADE)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title or f"Item {self.uniqueId}"

    def slug_text(self):
        return self.title

    @property
    def amount(self):
        return (self.quantity or 0) * (self.price or 0)


class Sales(Item):
    """One line on an invoice."""

    class Meta:
        verbose_name = "sale"
        verbose_name_plural = "sales"


class Inventory(Item):
    """Something in stock."""

    class Meta:
        verbose_name = "inventory item"
        verbose_name_plural = "inventory"
