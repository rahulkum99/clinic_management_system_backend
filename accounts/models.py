from django.contrib.auth.models import AbstractUser
from django.db import models

from base.base import BaseModel


class Role(BaseModel):
    class RoleName(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        CLINIC_ADMIN = "clinic_admin", "Clinic Admin"
        DOCTOR = "doctor", "Doctor"
        NURSE = "nurse", "Nurse"
        RECEPTIONIST = "receptionist", "Receptionist"
        LAB_TECH = "lab_tech", "Lab Tech"
        PHARMACIST = "pharmacist", "Pharmacist"
        ACCOUNTANT = "accountant", "Accountant"
        PATIENT = "patient", "Patient"

    name = models.CharField(max_length=30, choices=RoleName.choices, unique=True)
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(default=True)

    def __str__(self):
        return self.get_name_display()


class PermissionCatalog(BaseModel):
    """
    App-level permission matrix used by role-based access control.
    Example: module='appointments', action='edit'.
    """

    module = models.CharField(max_length=50)
    action = models.CharField(max_length=50)
    codename = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ("module", "action")

    def __str__(self):
        return self.codename


class RolePermission(BaseModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        PermissionCatalog,
        on_delete=models.CASCADE,
        related_name="permission_roles",
    )
    can_view = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        unique_together = ("role", "permission")

    def __str__(self):
        return f"{self.role} -> {self.permission}"


class User(AbstractUser, BaseModel):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    is_mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=255, blank=True)
    must_change_password = models.BooleanField(default=False)
    password_changed_at = models.DateTimeField(null=True, blank=True)

    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.username


class PasswordPolicy(BaseModel):
    """
    Password policy configuration for clinic authentication.
    Keep one active row and load it from admin/config.
    """

    min_length = models.PositiveSmallIntegerField(default=8)
    require_uppercase = models.BooleanField(default=True)
    require_lowercase = models.BooleanField(default=True)
    require_number = models.BooleanField(default=True)
    require_special_character = models.BooleanField(default=True)
    password_expiry_days = models.PositiveSmallIntegerField(default=90)
    prevent_last_n_passwords = models.PositiveSmallIntegerField(default=5)
    max_failed_attempts = models.PositiveSmallIntegerField(default=5)
    lockout_minutes = models.PositiveSmallIntegerField(default=15)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Password Policy (min={self.min_length})"


class AuthAuditTrail(BaseModel):
    class EventType(models.TextChoices):
        LOGIN_SUCCESS = "login_success", "Login Success"
        LOGIN_FAILED = "login_failed", "Login Failed"
        LOGOUT = "logout", "Logout"
        PASSWORD_CHANGED = "password_changed", "Password Changed"
        PASSWORD_RESET = "password_reset", "Password Reset"
        MFA_ENABLED = "mfa_enabled", "MFA Enabled"
        MFA_DISABLED = "mfa_disabled", "MFA Disabled"
        MFA_CHALLENGE_FAILED = "mfa_challenge_failed", "MFA Challenge Failed"

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="auth_audit_logs",
    )
    event_type = models.CharField(max_length=30, choices=EventType.choices)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    details = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.event_type} - {self.user}"
