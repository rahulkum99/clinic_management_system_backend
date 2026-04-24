from django.db import models

from base.base import BaseModel


class DoctorAvailabilitySlot(BaseModel):
    class WeekDay(models.IntegerChoices):
        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"
        SUNDAY = 7, "Sunday"

    doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="availability_slots",
    )
    weekday = models.PositiveSmallIntegerField(choices=WeekDay.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration_minutes = models.PositiveSmallIntegerField(default=15)
    max_patients_per_slot = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("doctor", "weekday", "start_time", "end_time")
        ordering = ["doctor", "weekday", "start_time"]

    def __str__(self):
        return f"{self.doctor} - {self.get_weekday_display()} {self.start_time}-{self.end_time}"


class Appointment(BaseModel):
    class AppointmentType(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"
        WALK_IN = "walk_in", "Walk In"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        CHECKED_IN = "checked_in", "Checked In"
        IN_CONSULTATION = "in_consultation", "In Consultation"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No Show"
        RESCHEDULED = "rescheduled", "Rescheduled"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="doctor_appointments",
    )
    appointment_type = models.CharField(max_length=15, choices=AppointmentType.choices)
    appointment_datetime = models.DateTimeField()
    estimated_duration_minutes = models.PositiveSmallIntegerField(default=15)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    reason_for_visit = models.TextField(blank=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True)
    reschedule_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["-appointment_datetime"]
        indexes = [
            models.Index(fields=["appointment_datetime"]),
            models.Index(fields=["status"]),
            models.Index(fields=["doctor", "appointment_datetime"]),
        ]

    def __str__(self):
        return f"{self.patient.patient_id} with {self.doctor} on {self.appointment_datetime}"


class QueueToken(BaseModel):
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name="queue_token",
    )
    token_number = models.PositiveIntegerField()
    queue_date = models.DateField()
    is_walk_in = models.BooleanField(default=False)
    called_at = models.DateTimeField(null=True, blank=True)
    served_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("queue_date", "token_number")
        ordering = ["queue_date", "token_number"]

    def __str__(self):
        return f"{self.queue_date} - Token {self.token_number}"


class AppointmentReminder(BaseModel):
    class Channel(models.TextChoices):
        SMS = "sms", "SMS"
        EMAIL = "email", "Email"
        WHATSAPP = "whatsapp", "WhatsApp"

    class ReminderStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name="reminders",
    )
    channel = models.CharField(max_length=15, choices=Channel.choices)
    scheduled_for = models.DateTimeField()
    sent_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=ReminderStatus.choices, default=ReminderStatus.PENDING)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["scheduled_for"]

    def __str__(self):
        return f"{self.appointment} [{self.channel}]"


class FollowUpPlan(BaseModel):
    class FollowUpStatus(models.TextChoices):
        DUE = "due", "Due"
        COMPLETED = "completed", "Completed"
        MISSED = "missed", "Missed"
        CANCELLED = "cancelled", "Cancelled"

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name="follow_up_plan",
    )
    follow_up_date = models.DateField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=FollowUpStatus.choices, default=FollowUpStatus.DUE)

    def __str__(self):
        return f"Follow-up for {self.appointment.patient.patient_id} on {self.follow_up_date}"
