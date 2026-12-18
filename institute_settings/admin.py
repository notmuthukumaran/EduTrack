from django.contrib import admin

from .models import InstituteSettings


@admin.register(InstituteSettings)
class InstituteSettingsAdmin(admin.ModelAdmin):

    list_display = (
        'institute_name',
        'email',
        'phone',
        'updated_at',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'updated_by',
    )

    fieldsets = (

        ('Institute Branding', {
            'fields': (
                'institute_name',
                'tagline',
                'logo',
                'cover_image',
                'favicon',
                'primary_color',
                'secondary_color',
            )
        }),

        ('Contact Information', {
            'fields': (
                'address',
                'phone',
                'alternate_phone',
                'email',
                'website',
                'whatsapp_number',
                'google_maps_url',
                'instagram_url',
                'linkedin_url',
            )
        }),

        ('Attendance Configuration', {
            'fields': (
                'check_in_method',
                'check_out_method',
                'qr_refresh_interval',
                'gps_accuracy_limit',
            )
        }),

        ('Institute Timings', {
            'fields': (
                'opening_time',
                'closing_time',
                'lunch_start_time',
                'lunch_end_time',
                'morning_session_name',
                'afternoon_session_name',
            )
        }),

        ('Fees and Receipts', {
            'fields': (
                'receipt_prefix',
                'authorized_signature',
                'institute_seal',
                'receipt_footer',
                'payment_instructions',
                'payment_qr',
                'upi_id',
            )
        }),

        ('Reports', {
            'fields': (
                'report_header',
                'report_footer',
            )
        }),

        ('Learning Configuration', {
            'fields': (
                'default_presentation_duration',
                'allow_late_task_submission',
                'allow_late_presentation_submission',
            )
        }),

        ('Audit Information', {
            'fields': (
                'updated_by',
                'created_at',
                'updated_at',
            )
        }),

    )

    def has_add_permission(self, request):

        return (
            request.user.role == 'admin'
            and super().has_add_permission(request)
            and not InstituteSettings.objects.exists()
        )

    def has_change_permission(self, request, obj=None):

        return (
            request.user.role == 'admin'
            and super().has_change_permission(request, obj)
        )

    def has_view_permission(self, request, obj=None):

        return (
            request.user.role == 'admin'
            and super().has_view_permission(request, obj)
        )

    def has_delete_permission(self, request, obj=None):

        return False

    def save_model(self, request, obj, form, change):

        obj.updated_by = request.user

        super().save_model(
            request,
            obj,
            form,
            change
        )