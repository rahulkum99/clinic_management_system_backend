from django.db import models

from base.base import BaseModel


class Ward(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    floor = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class Bed(BaseModel):
    class BedType(models.TextChoices):
        GENERAL = "general", "General"
        SEMI_PRIVATE = "semi_private", "Semi Private"
        PRIVATE = "private", "Private"
        ICU = "icu", "ICU"
        DAY_CARE = "day_care", "Day Care"

    class BedStatus(models.TextChoices):
        AVAILABLE = "available", "Available"
        OCCUPIED = "occupied", "Occupied"
        MAINTENANCE = "maintenance", "Maintenance"
        RESERVED = "reserved", "Reserved"

    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name="beds")
    bed_number = models.CharField(max_length=20)
    bed_type = models.CharField(max_length=20, choices=BedType.choices, default=BedType.GENERAL)
    status = models.CharField(max_length=15, choices=BedStatus.choices, default=BedStatus.AVAILABLE)
    daily_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("ward", "bed_number")
        ordering = ["ward__name", "bed_number"]

    def __str__(self):
        return f"{self.ward.code}-{self.bed_number}"


class Admission(BaseModel):
    class AdmissionStatus(models.TextChoices):
        ADMITTED = "admitted", "Admitted"
        TRANSFERRED = "transferred", "Transferred"
        DISCHARGED = "discharged", "Discharged"
        CANCELLED = "cancelled", "Cancelled"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="admissions",
    )
    attending_doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attending_admissions",
    )
    primary_bed = models.ForeignKey(
        Bed,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="current_admissions",
    )
    admitted_at = models.DateTimeField()
    expected_discharge_date = models.DateField(null=True, blank=True)
    discharge_at = models.DateTimeField(null=True, blank=True)
    admission_reason = models.TextField()
    diagnosis_on_admission = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=AdmissionStatus.choices, default=AdmissionStatus.ADMITTED)

    class Meta:
        ordering = ["-admitted_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["admitted_at"]),
        ]

    def __str__(self):
        return f"Admission - {self.patient.patient_id} ({self.status})"


class BedTransfer(BaseModel):
    admission = models.ForeignKey(
        Admission,
        on_delete=models.CASCADE,
        related_name="bed_transfers",
    )
    from_bed = models.ForeignKey(
        Bed,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfers_from",
    )
    to_bed = models.ForeignKey(
        Bed,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfers_to",
    )
    transfer_at = models.DateTimeField()
    reason = models.TextField(blank=True)
    transferred_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="performed_bed_transfers",
    )

    class Meta:
        ordering = ["-transfer_at"]

    def __str__(self):
        return f"Transfer - {self.admission.patient.patient_id} at {self.transfer_at}"


class NursingNote(BaseModel):
    admission = models.ForeignKey(
        Admission,
        on_delete=models.CASCADE,
        related_name="nursing_notes",
    )
    noted_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="nursing_entries",
    )
    note = models.TextField()
    recorded_at = models.DateTimeField()

    class Meta:
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"Nursing Note - {self.admission.patient.patient_id}"


class InpatientMedicationChart(BaseModel):
    class AdministrationStatus(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        GIVEN = "given", "Given"
        MISSED = "missed", "Missed"
        HOLD = "hold", "On Hold"

    admission = models.ForeignKey(
        Admission,
        on_delete=models.CASCADE,
        related_name="medication_chart_entries",
    )
    medicine_name = models.CharField(max_length=150)
    dose = models.CharField(max_length=100, blank=True)
    route = models.CharField(max_length=50, blank=True)
    frequency = models.CharField(max_length=100, blank=True)
    scheduled_for = models.DateTimeField()
    administered_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=AdministrationStatus.choices, default=AdministrationStatus.SCHEDULED)
    administered_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="administered_inpatient_medicines",
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["scheduled_for"]

    def __str__(self):
        return f"Medication - {self.admission.patient.patient_id} ({self.medicine_name})"


class InpatientProcedure(BaseModel):
    admission = models.ForeignKey(
        Admission,
        on_delete=models.CASCADE,
        related_name="procedures",
    )
    procedure_name = models.CharField(max_length=200)
    procedure_code = models.CharField(max_length=50, blank=True)
    performed_at = models.DateTimeField()
    performed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="performed_inpatient_procedures",
    )
    notes = models.TextField(blank=True)
    charge_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ["-performed_at"]

    def __str__(self):
        return f"Procedure - {self.admission.patient.patient_id} ({self.procedure_name})"


class DischargeSummary(BaseModel):
    admission = models.OneToOneField(
        Admission,
        on_delete=models.CASCADE,
        related_name="discharge_summary",
    )
    final_diagnosis = models.TextField()
    treatment_given = models.TextField(blank=True)
    condition_at_discharge = models.TextField(blank=True)
    discharge_medications = models.TextField(blank=True)
    follow_up_instructions = models.TextField(blank=True)
    prepared_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prepared_discharge_summaries",
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_discharge_summaries",
    )
    discharge_date = models.DateField()

    def __str__(self):
        return f"Discharge - {self.admission.patient.patient_id}"
