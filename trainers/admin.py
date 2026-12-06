from django.contrib import admin
from .models import Trainer


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):

    list_display = (
        'trainer_id',
        'user',
        'phone',
        'specialization',
        'experience',
        'joining_date',
        'status',
    )

    search_fields = (
        'trainer_id',
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__email',
        'specialization',
        'phone',
    )

    list_filter = (
        'gender',
        'status',
        'joining_date',
    )

    ordering = ('trainer_id',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )