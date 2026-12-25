import base64
import time
import qrcode

from io import BytesIO
from django.core import signing

from .models import InstituteLocation
from institute_settings.models import InstituteSettings


QR_SALT = 'edutrack-attendance-qr'


def get_qr_interval():

    config = InstituteSettings.get_settings()

    return config.qr_refresh_interval


def generate_qr_token(*, now=None, interval=None):

    institute = InstituteLocation.objects.filter(
        is_active=True
    ).first()

    if not institute:
        return None

    interval = get_qr_interval() if interval is None else interval
    now = time.time() if now is None else now
    current_slot = int(now) // interval

    payload = {
        'purpose': 'attendance',
        'institute_id': institute.id,
        'interval': interval,
        'slot': current_slot
    }

    signer = signing.Signer(salt=QR_SALT)

    return signer.sign_object(payload)


def verify_qr_token(token):

    if not isinstance(token, str) or not token or len(token) > 2048:

        return False, 'Invalid QR code.'

    signer = signing.Signer(salt=QR_SALT)

    try:

        payload = signer.unsign_object(token)

    except (signing.BadSignature, ValueError, TypeError):

        return False, 'Invalid QR code.'

    if not isinstance(payload, dict):

        return False, 'Invalid QR code.'

    if payload.get('purpose') != 'attendance':

        return False, 'Invalid attendance QR code.'

    interval = get_qr_interval()

    if payload.get('interval') != interval:

        return False, (
            'QR configuration has changed. '
            'Scan the latest QR code.'
        )

    current_slot = int(time.time()) // interval

    if payload.get('slot') != current_slot:

        return False, 'QR code expired. Scan the latest QR code.'

    institute_exists = InstituteLocation.objects.filter(
        id=payload.get('institute_id'),
        is_active=True
    ).exists()

    if not institute_exists:

        return False, 'Institute location is inactive.'

    return True, 'QR code verified successfully.'


def generate_qr_image(token):

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4
    )

    qr.add_data(token)

    qr.make(fit=True)

    image = qr.make_image(
        fill_color='black',
        back_color='white'
    )

    buffer = BytesIO()

    image.save(buffer, format='PNG')

    return base64.b64encode(
        buffer.getvalue()
    ).decode('utf-8')