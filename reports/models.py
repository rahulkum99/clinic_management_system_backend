from django.db import models

from base.base import BaseModel


class ReportDefinition(BaseModel):
    class ReportCategory(models.TextChoices):
        REVENUE = "revenue", "Revenue"
        APPOINTMENT = "appointment", "Appointment"
        DOCTOR_PRODUCTIVITY = "doctor_productivity", "Doctor Productivity"
        LAB = "lab", "Lab"
        PHARMACY = "pharmacy", "Pharmacy"
        COLLECTION = "collection", "Collection"
        PATIENT_RETENTION = "patient_retention", "Patient Retention"
        CUSTOM = "custom", "Custom"

    class OutputFormat(models.TextChoices):
        PDF = "pdf", "PDF"
        EXCEL = "excel", "Excel"
        CSV = "csv", "CSV"
        JSON = "json", "JSON"

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=40, unique=True)
    category = models.CharField(max_length=30, choices=ReportCategory.choices)
    description = models.TextField(blank=True)
    query_template = models.TextField(blank=True)
    default_filters = models.JSONField(default=dict, blank=True)
    default_output_format = models.CharField(
        max_length=10,
        choices=OutputFormat.choices,
        default=OutputFormat.PDF,
    )
    is_system_report = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class ReportRun(BaseModel):
    class RunStatus(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    report = models.ForeignKey(
        ReportDefinition,
        on_delete=models.CASCADE,
        related_name="runs",
    )
    requested_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="requested_report_runs",
    )
    branch = models.CharField(max_length=100, blank=True)
    filters = models.JSONField(default=dict, blank=True)
    output_format = models.CharField(max_length=10, choices=ReportDefinition.OutputFormat.choices)
    status = models.CharField(max_length=10, choices=RunStatus.choices, default=RunStatus.QUEUED)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    row_count = models.PositiveIntegerField(null=True, blank=True)
    file = models.FileField(upload_to="report_exports/", blank=True)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status"]), models.Index(fields=["created_at"])]

    def __str__(self):
        return f"{self.report.code} ({self.status})"


class ReportSchedule(BaseModel):
    class Frequency(models.TextChoices):
        DAILY = "daily", "Daily"
        WEEKLY = "weekly", "Weekly"
        MONTHLY = "monthly", "Monthly"
        CUSTOM = "custom", "Custom"

    report = models.ForeignKey(
        ReportDefinition,
        on_delete=models.CASCADE,
        related_name="schedules",
    )
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_report_schedules",
    )
    frequency = models.CharField(max_length=10, choices=Frequency.choices)
    cron_expression = models.CharField(max_length=100, blank=True)
    run_time = models.TimeField(null=True, blank=True)
    day_of_week = models.PositiveSmallIntegerField(null=True, blank=True)
    day_of_month = models.PositiveSmallIntegerField(null=True, blank=True)
    filters = models.JSONField(default=dict, blank=True)
    output_format = models.CharField(max_length=10, choices=ReportDefinition.OutputFormat.choices)
    email_recipients = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["is_active", "next_run_at"]

    def __str__(self):
        return f"Schedule - {self.report.code} ({self.frequency})"


class KpiSnapshot(BaseModel):
    class KpiType(models.TextChoices):
        DAILY_REVENUE = "daily_revenue", "Daily Revenue"
        MONTHLY_REVENUE = "monthly_revenue", "Monthly Revenue"
        APPOINTMENT_CONVERSION = "appointment_conversion", "Appointment Conversion"
        NO_SHOW_RATE = "no_show_rate", "No Show Rate"
        DOCTOR_PRODUCTIVITY = "doctor_productivity", "Doctor Productivity"
        LAB_SALES = "lab_sales", "Lab Sales"
        PHARMACY_SALES = "pharmacy_sales", "Pharmacy Sales"
        DUE_COLLECTION = "due_collection", "Due Collection"
        PATIENT_RETENTION = "patient_retention", "Patient Retention"

    kpi_type = models.CharField(max_length=30, choices=KpiType.choices)
    metric_date = models.DateField()
    branch = models.CharField(max_length=100, blank=True)
    metric_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    metric_count = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("kpi_type", "metric_date", "branch")
        ordering = ["-metric_date"]
        indexes = [models.Index(fields=["kpi_type", "metric_date"])]

    def __str__(self):
        return f"{self.kpi_type} - {self.metric_date}"


class ReportShareLog(BaseModel):
    class DeliveryChannel(models.TextChoices):
        DOWNLOAD = "download", "Download"
        EMAIL = "email", "Email"
        API = "api", "API"

    report_run = models.ForeignKey(
        ReportRun,
        on_delete=models.CASCADE,
        related_name="share_logs",
    )
    channel = models.CharField(max_length=10, choices=DeliveryChannel.choices)
    recipient = models.CharField(max_length=255, blank=True)
    shared_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shared_reports",
    )
    shared_at = models.DateTimeField()
    status = models.CharField(max_length=30, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-shared_at"]

    def __str__(self):
        return f"{self.report_run} via {self.channel}"
