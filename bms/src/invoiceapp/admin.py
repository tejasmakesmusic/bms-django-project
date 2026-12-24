from django.contrib import admin

from .models import Client, Inventory, Invoice, Sales


def money(currency, amount):
    return f"{currency}{amount:,.2f}"


class SalesInline(admin.TabularInline):
    model = Sales
    fields = ["title", "Category", "quantity", "price", "currency"]
    extra = 1


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["clientName", "state", "phoneNumber", "emailAddress"]
    list_filter = ["state"]
    search_fields = ["clientName", "gstnumber", "emailAddress"]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ["number", "client", "status", "dueDate", "total"]
    list_filter = ["status", "paymentTerms"]
    search_fields = ["number", "title", "client__clientName"]
    autocomplete_fields = ["client"]
    inlines = [SalesInline]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("client").prefetch_related("sales_set")

    @admin.display(description="Total")
    def total(self, invoice):
        return " + ".join(money(*pair) for pair in invoice.totals().items()) or "-"


class ItemAdmin(admin.ModelAdmin):
    list_display = ["title", "Category", "quantity", "unit_price", "value"]
    list_filter = ["Category", "currency"]
    search_fields = ["title", "description"]
    autocomplete_fields = ["invoice"]

    @admin.display(description="Price", ordering="price")
    def unit_price(self, item):
        return money(item.currency, item.price or 0)

    @admin.display(description="Value")
    def value(self, item):
        return money(item.currency, item.amount)


admin.site.register(Sales, ItemAdmin)
admin.site.register(Inventory, ItemAdmin)
