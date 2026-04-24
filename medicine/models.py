from django.db import models

from base.base import BaseModel


class DrugGeneric(BaseModel):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class DrugBrand(BaseModel):
    class DosageForm(models.TextChoices):
        TABLET = "tablet", "Tablet"
        CAPSULE = "capsule", "Capsule"
        SYRUP = "syrup", "Syrup"
        INJECTION = "injection", "Injection"
        OINTMENT = "ointment", "Ointment"
        DROPS = "drops", "Drops"
        INHALER = "inhaler", "Inhaler"
        OTHER = "other", "Other"

    generic = models.ForeignKey(
        DrugGeneric,
        on_delete=models.CASCADE,
        related_name="brands",
    )
    brand_name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, unique=True)
    strength = models.CharField(max_length=50, blank=True)
    dosage_form = models.CharField(max_length=20, choices=DosageForm.choices, default=DosageForm.TABLET)
    manufacturer = models.CharField(max_length=150, blank=True)
    mrp = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("generic", "brand_name", "strength", "dosage_form")
        ordering = ["brand_name"]

    def __str__(self):
        return f"{self.brand_name} ({self.strength})"


class DrugVendorMap(BaseModel):
    drug_brand = models.ForeignKey(
        DrugBrand,
        on_delete=models.CASCADE,
        related_name="vendor_mappings",
    )
    vendor = models.ForeignKey(
        "inventory.Vendor",
        on_delete=models.CASCADE,
        related_name="drug_mappings",
    )
    vendor_product_code = models.CharField(max_length=50, blank=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lead_time_days = models.PositiveSmallIntegerField(default=0)
    is_preferred = models.BooleanField(default=False)

    class Meta:
        unique_together = ("drug_brand", "vendor")

    def __str__(self):
        return f"{self.drug_brand} - {self.vendor.name}"


class MedicineStockBatch(BaseModel):
    drug_brand = models.ForeignKey(
        DrugBrand,
        on_delete=models.CASCADE,
        related_name="stock_batches",
    )
    store = models.ForeignKey(
        "inventory.Store",
        on_delete=models.CASCADE,
        related_name="medicine_batches",
    )
    batch_number = models.CharField(max_length=50)
    expiry_date = models.DateField()
    quantity_in_stock = models.PositiveIntegerField(default=0)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reorder_level = models.PositiveIntegerField(default=0)
    reorder_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("drug_brand", "store", "batch_number")
        ordering = ["expiry_date"]
        indexes = [
            models.Index(fields=["expiry_date"]),
            models.Index(fields=["quantity_in_stock"]),
        ]

    def __str__(self):
        return f"{self.drug_brand.brand_name} - {self.batch_number}"


class DrugInteraction(BaseModel):
    class Severity(models.TextChoices):
        MILD = "mild", "Mild"
        MODERATE = "moderate", "Moderate"
        SEVERE = "severe", "Severe"

    primary_drug = models.ForeignKey(
        DrugGeneric,
        on_delete=models.CASCADE,
        related_name="primary_interactions",
    )
    interacting_drug = models.ForeignKey(
        DrugGeneric,
        on_delete=models.CASCADE,
        related_name="secondary_interactions",
    )
    severity = models.CharField(max_length=10, choices=Severity.choices)
    effect_description = models.TextField()
    recommendation = models.TextField(blank=True)

    class Meta:
        unique_together = ("primary_drug", "interacting_drug")

    def __str__(self):
        return f"{self.primary_drug} + {self.interacting_drug} ({self.severity})"


class DrugAllergyAlert(BaseModel):
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="drug_allergy_alerts",
    )
    drug_generic = models.ForeignKey(
        DrugGeneric,
        on_delete=models.CASCADE,
        related_name="allergy_alerts",
    )
    reaction = models.CharField(max_length=255, blank=True)
    severity = models.CharField(max_length=50, blank=True)
    noted_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_allergy_alerts",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("patient", "drug_generic")

    def __str__(self):
        return f"Allergy: {self.patient.patient_id} - {self.drug_generic.name}"
