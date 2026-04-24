from django.db import models

from base.base import BaseModel


class Consultation(BaseModel):
    class ConsultationStatus(models.TextChoices):
        OPEN = "open", "Open"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    appointment = models.OneToOneField(
        "appointments.Appointment",
        on_delete=models.CASCADE,
        related_name="consultation",
    )
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="consultations",
    )
    doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="consultations",
    )
    check_in_at = models.DateTimeField(null=True, blank=True)
    check_out_at = models.DateTimeField(null=True, blank=True)
    chief_complaint = models.TextField(blank=True)
    diagnosis = models.TextField(blank=True)
    icd_code = models.CharField(max_length=20, blank=True)
    treatment_plan = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=ConsultationStatus.choices, default=ConsultationStatus.OPEN)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["follow_up_date"]),
        ]

    def __str__(self):
        return f"Consultation - {self.patient.patient_id} ({self.doctor})"


class VitalRecord(BaseModel):
    consultation = models.OneToOneField(
        Consultation,
        on_delete=models.CASCADE,
        related_name="vitals",
    )
    blood_pressure_systolic = models.PositiveSmallIntegerField(null=True, blank=True)
    blood_pressure_diastolic = models.PositiveSmallIntegerField(null=True, blank=True)
    pulse_rate = models.PositiveSmallIntegerField(null=True, blank=True)
    respiratory_rate = models.PositiveSmallIntegerField(null=True, blank=True)
    temperature_celsius = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    spo2_percentage = models.PositiveSmallIntegerField(null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    bmi = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Vitals - {self.consultation.patient.patient_id}"


class SoapNote(BaseModel):
    consultation = models.OneToOneField(
        Consultation,
        on_delete=models.CASCADE,
        related_name="soap_note",
    )
    subjective = models.TextField(blank=True)
    objective = models.TextField(blank=True)
    assessment = models.TextField(blank=True)
    plan = models.TextField(blank=True)

    def __str__(self):
        return f"SOAP - {self.consultation.patient.patient_id}"


class Referral(BaseModel):
    class ReferralType(models.TextChoices):
        SPECIALIST = "specialist", "Specialist"
        LAB = "lab", "Lab"
        IMAGING = "imaging", "Imaging"
        OTHER = "other", "Other"

    class ReferralStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        COMPLETED = "completed", "Completed"
        DECLINED = "declined", "Declined"

    consultation = models.ForeignKey(
        Consultation,
        on_delete=models.CASCADE,
        related_name="referrals",
    )
    referral_type = models.CharField(max_length=20, choices=ReferralType.choices)
    referred_to = models.CharField(max_length=150)
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=ReferralStatus.choices, default=ReferralStatus.PENDING)
    referred_date = models.DateField()
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-referred_date"]

    def __str__(self):
        return f"{self.referral_type} referral for {self.consultation.patient.patient_id}"


class Prescription(BaseModel):
    consultation = models.OneToOneField(
        Consultation,
        on_delete=models.CASCADE,
        related_name="prescription",
    )
    advice = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    next_review_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Prescription - {self.consultation.patient.patient_id}"


class PrescriptionItem(BaseModel):
    class FrequencyUnit(models.TextChoices):
        DAY = "day", "Day"
        WEEK = "week", "Week"
        MONTH = "month", "Month"

    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="items",
    )
    medicine_name = models.CharField(max_length=150)
    dosage = models.CharField(max_length=100, blank=True)
    frequency = models.CharField(max_length=100, blank=True)
    duration = models.PositiveSmallIntegerField(null=True, blank=True)
    duration_unit = models.CharField(max_length=10, choices=FrequencyUnit.choices, default=FrequencyUnit.DAY)
    route = models.CharField(max_length=50, blank=True)
    instructions = models.TextField(blank=True)

    def __str__(self):
        return f"{self.prescription.consultation.patient.patient_id} - {self.medicine_name}"
