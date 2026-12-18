from django.core.exceptions import ValidationError


def validate_image_size(image):

    max_size = 2 * 1024 * 1024

    if image.size > max_size:
        raise ValidationError(
            'Image size must not exceed 2 MB.'
        )