from django.db import models

from base.base import BaseModel


class Dispense(BaseModel):
    class DispenseStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PARTIALLY_DISPENSED = "partially_dispensed", "Partially Dispensed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    prescription = models.ForeignKey(
        "consultations.Prescription",
        on_delete=models.CASCADE,
        related_name="dispenses",
    )
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="dispenses",
    )
    dispensed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dispensed_prescriptions",
    )
    dispense_number = models.CharField(max_length=30, unique=True)
    status = models.CharField(max_length=20, choices=DispenseStatus.choices, default=DispenseStatus.DRAFT)
    dispensed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["dispense_number"]), models.Index(fields=["status"])]

    def __str__(self):
        return self.dispense_number


class DispenseItem(BaseModel):
    class ItemStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        DISPENSED = "dispensed", "Dispensed"
        PARTIAL = "partial", "Partial"
        OUT_OF_STOCK = "out_of_stock", "Out of Stock"
        CANCELLED = "cancelled", "Cancelled"

    dispense = models.ForeignKey(
        Dispense,
        on_delete=models.CASCADE,
        related_name="items",
    )
    prescription_item = models.ForeignKey(
        "consultations.PrescriptionItem",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dispense_items",
    )
    drug_brand = models.ForeignKey(
        "medicine.DrugBrand",
        on_delete=models.CASCADE,
        related_name="dispense_items",
    )
    stock_batch = models.ForeignKey(
        "medicine.MedicineStockBatch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dispense_items",
    )
    quantity_prescribed = models.PositiveIntegerField(default=1)
    quantity_dispensed = models.PositiveIntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=ItemStatus.choices, default=ItemStatus.PENDING)

    def __str__(self):
        return f"{self.dispense.dispense_number} - {self.drug_brand.brand_name}"


class PharmacySale(BaseModel):
    class SaleStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        PARTIAL_REFUNDED = "partial_refunded", "Partial Refunded"
        REFUNDED = "refunded", "Refunded"

    sale_number = models.CharField(max_length=30, unique=True)
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pharmacy_sales",
    )
    dispense = models.OneToOneField(
        Dispense,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sale",
    )
    billed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pharmacy_bills",
    )
    billing_invoice = models.ForeignKey(
        "billing.Invoice",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pharmacy_sales",
    )
    sold_at = models.DateTimeField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=SaleStatus.choices, default=SaleStatus.DRAFT)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-sold_at"]
        indexes = [models.Index(fields=["sale_number"]), models.Index(fields=["status"])]

    def __str__(self):
        return self.sale_number


class PharmacySaleItem(BaseModel):
    sale = models.ForeignKey(
        PharmacySale,
        on_delete=models.CASCADE,
        related_name="items",
    )
    drug_brand = models.ForeignKey(
        "medicine.DrugBrand",
        on_delete=models.CASCADE,
        related_name="sale_items",
    )
    stock_batch = models.ForeignKey(
        "medicine.MedicineStockBatch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sale_items",
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.sale.sale_number} - {self.drug_brand.brand_name}"


class PharmacyPayment(BaseModel):
    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Cash"
        CARD = "card", "Card"
        UPI = "upi", "UPI"
        BANK_TRANSFER = "bank_transfer", "Bank Transfer"
        INSURANCE = "insurance", "Insurance"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    sale = models.ForeignKey(
        PharmacySale,
        on_delete=models.CASCADE,
        related_name="payments",
    )
    received_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_pharmacy_payments",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    status = models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    transaction_reference = models.CharField(max_length=100, blank=True)
    paid_on = models.DateTimeField()
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-paid_on"]

    def __str__(self):
        return f"{self.sale.sale_number} - {self.amount}"


class PharmacyReturn(BaseModel):
    class ReturnStatus(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PROCESSED = "processed", "Processed"

    sale_item = models.ForeignKey(
        PharmacySaleItem,
        on_delete=models.CASCADE,
        related_name="returns",
    )
    quantity = models.PositiveIntegerField(default=1)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=ReturnStatus.choices, default=ReturnStatus.REQUESTED)
    processed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="processed_pharmacy_returns",
    )
    processed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Return {self.quantity} - {self.sale_item.sale.sale_number}"
