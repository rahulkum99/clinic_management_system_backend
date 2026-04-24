from django.db import models

from base.base import BaseModel


class Patient(BaseModel):
    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    patient_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Gender.choices)

    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)

    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)

    blood_group = models.CharField(max_length=5, blank=True)
    allergies = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["first_name", "last_name"]
        indexes = [
            models.Index(fields=["patient_id"]),
            models.Index(fields=["phone_number"]),
            models.Index(fields=["first_name", "last_name"]),
        ]

    def __str__(self):
        return f"{self.patient_id} - {self.first_name} {self.last_name}".strip()


class PatientGuardian(BaseModel):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="guardians",
    )
    full_name = models.CharField(max_length=150)
    relation = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} ({self.relation})"


class PatientMedicalHistory(BaseModel):
    patient = models.OneToOneField(
        Patient,
        on_delete=models.CASCADE,
        related_name="medical_history",
    )
    chronic_conditions = models.TextField(blank=True)
    past_surgeries = models.TextField(blank=True)
    family_history = models.TextField(blank=True)
    current_medications = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Medical History - {self.patient.patient_id}"


class PatientTimelineEntry(BaseModel):
    class EntryType(models.TextChoices):
        REGISTRATION = "registration", "Registration"
        VISIT = "visit", "Visit"
        LAB = "lab", "Lab"
        PRESCRIPTION = "prescription", "Prescription"
        BILLING = "billing", "Billing"
        OTHER = "other", "Other"

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="timeline_entries",
    )
    entry_type = models.CharField(max_length=20, choices=EntryType.choices)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    event_datetime = models.DateTimeField()

    class Meta:
        ordering = ["-event_datetime"]
        indexes = [models.Index(fields=["event_datetime"])]

    def __str__(self):
        return f"{self.patient.patient_id} - {self.title}"


class PatientDocument(BaseModel):
    class DocumentType(models.TextChoices):
        ID_PROOF = "id_proof", "ID Proof"
        LAB_REPORT = "lab_report", "Lab Report"
        PRESCRIPTION = "prescription", "Prescription"
        INSURANCE_CARD = "insurance_card", "Insurance Card"
        OTHER = "other", "Other"

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    document_type = models.CharField(max_length=30, choices=DocumentType.choices)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="patient_documents/")
    issued_on = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.patient.patient_id} - {self.title}"
