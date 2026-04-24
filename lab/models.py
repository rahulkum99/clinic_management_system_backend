from django.db import models

from base.base import BaseModel


class LabTest(BaseModel):
    class SampleType(models.TextChoices):
        BLOOD = "blood", "Blood"
        URINE = "urine", "Urine"
        STOOL = "stool", "Stool"
        SWAB = "swab", "Swab"
        IMAGING = "imaging", "Imaging"
        OTHER = "other", "Other"

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=30, unique=True)
    sample_type = models.CharField(max_length=20, choices=SampleType.choices)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    turnaround_hours = models.PositiveIntegerField(default=24)
    preparation_instructions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class LabTestParameter(BaseModel):
    class ResultType(models.TextChoices):
        NUMERIC = "numeric", "Numeric"
        TEXT = "text", "Text"
        BOOLEAN = "boolean", "Boolean"

    test = models.ForeignKey(
        LabTest,
        on_delete=models.CASCADE,
        related_name="parameters",
    )
    name = models.CharField(max_length=100)
    result_type = models.CharField(max_length=10, choices=ResultType.choices, default=ResultType.NUMERIC)
    unit = models.CharField(max_length=30, blank=True)
    reference_range_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reference_range_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reference_text = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = ("test", "name")

    def __str__(self):
        return f"{self.test.code} - {self.name}"


class LabOrder(BaseModel):
    class OrderStatus(models.TextChoices):
        ORDERED = "ordered", "Ordered"
        SAMPLE_COLLECTED = "sample_collected", "Sample Collected"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    order_number = models.CharField(max_length=30, unique=True)
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="lab_orders",
    )
    appointment = models.ForeignKey(
        "appointments.Appointment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lab_orders",
    )
    referred_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="referred_lab_orders",
    )
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.ORDERED)
    ordered_at = models.DateTimeField()
    clinical_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-ordered_at"]
        indexes = [models.Index(fields=["order_number"]), models.Index(fields=["status"])]

    def __str__(self):
        return self.order_number


class LabOrderItem(BaseModel):
    class ItemStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SAMPLE_COLLECTED = "sample_collected", "Sample Collected"
        PROCESSING = "processing", "Processing"
        VERIFIED = "verified", "Verified"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    lab_order = models.ForeignKey(
        LabOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )
    lab_test = models.ForeignKey(
        LabTest,
        on_delete=models.CASCADE,
        related_name="order_items",
    )
    status = models.CharField(max_length=20, choices=ItemStatus.choices, default=ItemStatus.PENDING)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ("lab_order", "lab_test")

    def __str__(self):
        return f"{self.lab_order.order_number} - {self.lab_test.code}"


class SampleCollection(BaseModel):
    order_item = models.OneToOneField(
        LabOrderItem,
        on_delete=models.CASCADE,
        related_name="sample_collection",
    )
    sample_barcode = models.CharField(max_length=50, unique=True)
    sample_type = models.CharField(max_length=20, choices=LabTest.SampleType.choices)
    collected_at = models.DateTimeField()
    collected_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="collected_samples",
    )
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.sample_barcode} - {self.order_item.lab_order.order_number}"


class LabResult(BaseModel):
    class VerificationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        VERIFIED = "verified", "Verified"
        APPROVED = "approved", "Approved"

    order_item = models.OneToOneField(
        LabOrderItem,
        on_delete=models.CASCADE,
        related_name="result",
    )
    entered_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="entered_lab_results",
    )
    verified_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_lab_results",
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_lab_results",
    )
    verification_status = models.CharField(
        max_length=10,
        choices=VerificationStatus.choices,
        default=VerificationStatus.DRAFT,
    )
    entered_at = models.DateTimeField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    report_file = models.FileField(upload_to="lab_reports/", blank=True)
    comments = models.TextField(blank=True)

    def __str__(self):
        return f"Result - {self.order_item.lab_order.order_number}"


class LabResultEntry(BaseModel):
    class ResultFlag(models.TextChoices):
        NORMAL = "normal", "Normal"
        HIGH = "high", "High"
        LOW = "low", "Low"
        CRITICAL = "critical", "Critical"
        ABNORMAL = "abnormal", "Abnormal"

    lab_result = models.ForeignKey(
        LabResult,
        on_delete=models.CASCADE,
        related_name="entries",
    )
    parameter = models.ForeignKey(
        LabTestParameter,
        on_delete=models.CASCADE,
        related_name="result_entries",
    )
    numeric_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    text_value = models.CharField(max_length=255, blank=True)
    boolean_value = models.BooleanField(null=True, blank=True)
    unit = models.CharField(max_length=30, blank=True)
    reference_range_text = models.CharField(max_length=100, blank=True)
    result_flag = models.CharField(max_length=10, choices=ResultFlag.choices, default=ResultFlag.NORMAL)
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = ("lab_result", "parameter")

    def __str__(self):
        return f"{self.lab_result.order_item.lab_order.order_number} - {self.parameter.name}"
