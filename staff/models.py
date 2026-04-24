from django.db import models

from base.base import BaseModel


class StaffProfile(BaseModel):
    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full Time"
        PART_TIME = "part_time", "Part Time"
        CONSULTANT = "consultant", "Consultant"
        CONTRACT = "contract", "Contract"

    class EmploymentStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        ON_LEAVE = "on_leave", "On Leave"
        INACTIVE = "inactive", "Inactive"
        TERMINATED = "terminated", "Terminated"

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    employee_id = models.CharField(max_length=30, unique=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    date_of_joining = models.DateField()
    employment_type = models.CharField(max_length=15, choices=EmploymentType.choices)
    employment_status = models.CharField(max_length=15, choices=EmploymentStatus.choices, default=EmploymentStatus.ACTIVE)
    reporting_manager = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_staff_profiles",
    )
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["employee_id"]

    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name() or self.user.username}"


class StaffCredential(BaseModel):
    class CredentialType(models.TextChoices):
        LICENSE = "license", "License"
        CERTIFICATION = "certification", "Certification"
        DEGREE = "degree", "Degree"
        ID_PROOF = "id_proof", "ID Proof"
        OTHER = "other", "Other"

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name="credentials",
    )
    credential_type = models.CharField(max_length=20, choices=CredentialType.choices)
    title = models.CharField(max_length=200)
    issuing_authority = models.CharField(max_length=150, blank=True)
    credential_number = models.CharField(max_length=100, blank=True)
    issued_on = models.DateField(null=True, blank=True)
    expires_on = models.DateField(null=True, blank=True)
    document = models.FileField(upload_to="staff_credentials/", blank=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.staff.employee_id} - {self.title}"


class Shift(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    grace_minutes = models.PositiveSmallIntegerField(default=0)
    is_night_shift = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class DutyRoster(BaseModel):
    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name="roster_entries",
    )
    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name="roster_entries",
    )
    duty_date = models.DateField()
    location = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("staff", "duty_date")
        ordering = ["-duty_date"]
        indexes = [models.Index(fields=["duty_date"])]

    def __str__(self):
        return f"{self.staff.employee_id} - {self.duty_date}"


class Attendance(BaseModel):
    class AttendanceStatus(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        HALF_DAY = "half_day", "Half Day"
        LATE = "late", "Late"
        HOLIDAY = "holiday", "Holiday"
        WEEK_OFF = "week_off", "Week Off"

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    attendance_date = models.DateField()
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=AttendanceStatus.choices)
    worked_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    remarks = models.TextField(blank=True)

    class Meta:
        unique_together = ("staff", "attendance_date")
        ordering = ["-attendance_date"]
        indexes = [models.Index(fields=["attendance_date"]), models.Index(fields=["status"])]

    def __str__(self):
        return f"{self.staff.employee_id} - {self.attendance_date} ({self.status})"


class LeaveRequest(BaseModel):
    class LeaveType(models.TextChoices):
        CASUAL = "casual", "Casual"
        SICK = "sick", "Sick"
        EARNED = "earned", "Earned"
        MATERNITY = "maternity", "Maternity"
        PATERNITY = "paternity", "Paternity"
        UNPAID = "unpaid", "Unpaid"

    class LeaveStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name="leave_requests",
    )
    leave_type = models.CharField(max_length=15, choices=LeaveType.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=LeaveStatus.choices, default=LeaveStatus.PENDING)
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_leave_requests",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    approver_remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status"])]

    def __str__(self):
        return f"{self.staff.employee_id} {self.start_date} to {self.end_date}"


class DoctorIncentiveRule(BaseModel):
    class RuleType(models.TextChoices):
        PERCENTAGE = "percentage", "Percentage"
        FIXED = "fixed", "Fixed"
        TIERED = "tiered", "Tiered"

    doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="incentive_rules",
    )
    rule_name = models.CharField(max_length=120)
    rule_type = models.CharField(max_length=10, choices=RuleType.choices)
    percentage_value = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fixed_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    min_threshold_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_threshold_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    applicable_from = models.DateField()
    applicable_to = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-applicable_from"]

    def __str__(self):
        return f"{self.doctor} - {self.rule_name}"


class DoctorIncentivePayout(BaseModel):
    class PayoutStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        APPROVED = "approved", "Approved"
        PAID = "paid", "Paid"
        CANCELLED = "cancelled", "Cancelled"

    doctor = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="incentive_payouts",
    )
    rule = models.ForeignKey(
        DoctorIncentiveRule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payouts",
    )
    period_start = models.DateField()
    period_end = models.DateField()
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    incentive_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=PayoutStatus.choices, default=PayoutStatus.DRAFT)
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_incentive_payouts",
    )
    paid_on = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-period_end"]
        unique_together = ("doctor", "period_start", "period_end")

    def __str__(self):
        return f"{self.doctor} - {self.period_start} to {self.period_end}"
