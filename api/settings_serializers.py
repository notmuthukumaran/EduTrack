from rest_framework import serializers

from institute_settings.models import InstituteSettings
from attendance.models import InstituteLocation


class InstituteSettingsSerializer(serializers.ModelSerializer):

    class Meta:

        model = InstituteSettings

        exclude = ['singleton_id']

        read_only_fields = [
            'id',
            'updated_by',
            'created_at',
            'updated_at',
        ]


class InstituteBrandingSerializer(serializers.ModelSerializer):

    class Meta:

        model = InstituteSettings

        fields = [
            'institute_name',
            'tagline',
            'logo',
            'cover_image',
            'favicon',
            'primary_color',
            'secondary_color',
            'address',
            'phone',
            'email',
            'website',
        ]


class InstituteLocationSerializer(serializers.ModelSerializer):

    class Meta:

        model = InstituteLocation

        fields = [
            'id',
            'institute_name',
            'latitude',
            'longitude',
            'radius',
            'is_active',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'institute_name',
            'is_active',
            'updated_at',
        ]