from math import radians, sin, cos, sqrt, asin, isfinite
from .models import InstituteLocation
from institute_settings.models import InstituteSettings

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371000

    lat1 = radians(float(lat1))
    lon1 = radians(float(lon1))

    lat2 = radians(float(lat2))
    lon2 = radians(float(lon2))

    difference_latitude = lat2 - lat1
    difference_longitude = lon2 - lon1

    a = (
        sin(difference_latitude / 2) ** 2
        + cos(lat1)
        * cos(lat2)
        * sin(difference_longitude / 2) ** 2
    )

    a = max(0, min(1, a))

    distance = 2 * earth_radius * asin(sqrt(a))

    return distance


def verify_location(latitude, longitude):

    try:

        latitude = float(latitude)
        longitude = float(longitude)

    except (TypeError, ValueError, OverflowError):

        return False, 'Invalid GPS coordinates.'

    if not isfinite(latitude) or not isfinite(longitude):

        return False, 'Invalid GPS coordinates.'

    if not -90 <= latitude <= 90:

        return False, 'Invalid latitude.'

    if not -180 <= longitude <= 180:

        return False, 'Invalid longitude.'

    institute = InstituteLocation.objects.filter(
        is_active=True
    ).first()

    if not institute:

        return False, 'Institute location is not configured.'

    distance = calculate_distance(
        institute.latitude,
        institute.longitude,
        latitude,
        longitude
    )

    if distance <= institute.radius:

        return True, f'Location verified. Distance: {distance:.2f} meters.'

    return False, f'Outside institute radius. Distance: {distance:.2f} meters.'
def verify_gps(latitude, longitude, accuracy):

    try:
        accuracy = float(accuracy)

    except (TypeError, ValueError, OverflowError):

        return False, 'Invalid GPS accuracy.'

    if not isfinite(accuracy) or accuracy <= 0:

        return False, 'Invalid GPS accuracy.'

    config = InstituteSettings.get_settings()

    accuracy_limit = config.gps_accuracy_limit

    if accuracy > accuracy_limit:

        return False, (
            f'GPS accuracy must be within {accuracy_limit} meters. '
            'Enable precise location and try again.'
        )

    return verify_location(latitude, longitude)
def attendance_snapshot(attendance):

    fields = [
        'status',
        'check_in',
        'check_out',
        'lunch_out',
        'lunch_in',
        'morning_session',
        'afternoon_session',
        'check_in_latitude',
        'check_in_longitude',
        'check_out_latitude',
        'check_out_longitude',
        'remarks',
    ]

    data = {
        'student_id': attendance.student_id,
        'date': attendance.date.isoformat(),
    }

    for field in fields:

        value = getattr(attendance, field)

        if hasattr(value, 'isoformat'):

            value = value.isoformat()

        elif value is not None and not isinstance(
            value, (str, int, float, bool)
        ):

            value = str(value)

        data[field] = value

    return data