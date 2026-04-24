from django.db import models

from base.base import BaseModel


class Vendor(BaseModel):
    name = models.CharField(max_length=150, unique=True)
    contact_person = models.CharField(max_length=120, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Store(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    location = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class InventoryItem(BaseModel):
    class ItemCategory(models.TextChoices):
        CONSUMABLE = "consumable", "Consumable"
        MEDICAL_SUPPLY = "medical_supply", "Medical Supply"
        DRUG = "drug", "Drug"
        LAB_ITEM = "lab_item", "Lab Item"
        OTHER = "other", "Other"

    name = models.CharField(max_length=150)
    sku = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20, choices=ItemCategory.choices)
    unit = models.CharField(max_length=20, default="unit")
    reorder_level = models.PositiveIntegerField(default=0)
    reorder_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("name", "category")
        ordering = ["name"]

    def __str__(self):
        return f"{self.sku} - {self.name}"


class ItemStock(BaseModel):
    item = models.ForeignKey(
        InventoryItem,
        on_delete=models.CASCADE,
        related_name="stocks",
    )
    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="item_stocks",
    )
    batch_number = models.CharField(max_length=50, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    quantity_on_hand = models.PositiveIntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_restocked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("item", "store", "batch_number")
        ordering = ["item__name"]

    def __str__(self):
        return f"{self.item.name} @ {self.store.code} ({self.quantity_on_hand})"


class PurchaseOrder(BaseModel):
    class OrderStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        SENT = "sent", "Sent"
        PARTIALLY_RECEIVED = "partially_received", "Partially Received"
        RECEIVED = "received", "Received"
        CANCELLED = "cancelled", "Cancelled"

    po_number = models.CharField(max_length=30, unique=True)
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="purchase_orders",
    )
    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="purchase_orders",
    )
    ordered_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="raised_purchase_orders",
    )
    order_date = models.DateField()
    expected_delivery_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.DRAFT)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-order_date"]
        indexes = [models.Index(fields=["po_number"]), models.Index(fields=["status"])]

    def __str__(self):
        return self.po_number


class PurchaseOrderItem(BaseModel):
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )
    item = models.ForeignKey(
        InventoryItem,
        on_delete=models.CASCADE,
        related_name="purchase_order_items",
    )
    quantity_ordered = models.PositiveIntegerField()
    quantity_received = models.PositiveIntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ("purchase_order", "item")

    def __str__(self):
        return f"{self.purchase_order.po_number} - {self.item.name}"


class GoodsReceivedNote(BaseModel):
    grn_number = models.CharField(max_length=30, unique=True)
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name="grns",
    )
    received_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_grns",
    )
    received_date = models.DateField()
    invoice_reference = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-received_date"]

    def __str__(self):
        return self.grn_number


class StockMovement(BaseModel):
    class MovementType(models.TextChoices):
        IN = "in", "Stock In"
        OUT = "out", "Stock Out"
        TRANSFER = "transfer", "Transfer"
        ADJUSTMENT = "adjustment", "Adjustment"
        WASTAGE = "wastage", "Wastage"

    item_stock = models.ForeignKey(
        ItemStock,
        on_delete=models.CASCADE,
        related_name="movements",
    )
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    quantity = models.IntegerField()
    movement_date = models.DateTimeField()
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=50, blank=True)
    reason = models.TextField(blank=True)
    performed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stock_movements",
    )

    class Meta:
        ordering = ["-movement_date"]
        indexes = [models.Index(fields=["movement_type"]), models.Index(fields=["movement_date"])]

    def __str__(self):
        return f"{self.item_stock.item.name} - {self.movement_type} ({self.quantity})"


class StockAlert(BaseModel):
    class AlertType(models.TextChoices):
        LOW_STOCK = "low_stock", "Low Stock"
        NEAR_EXPIRY = "near_expiry", "Near Expiry"
        OUT_OF_STOCK = "out_of_stock", "Out of Stock"

    item_stock = models.ForeignKey(
        ItemStock,
        on_delete=models.CASCADE,
        related_name="alerts",
    )
    alert_type = models.CharField(max_length=20, choices=AlertType.choices)
    message = models.CharField(max_length=255)
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_stock_alerts",
    )

    class Meta:
        ordering = ["is_resolved", "-created_at"]

    def __str__(self):
        return f"{self.alert_type} - {self.item_stock.item.name}"
