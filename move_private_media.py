
import os
import shutil

from pathlib import Path


os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

import django

django.setup()


from django.conf import settings


public_root = Path(settings.MEDIA_ROOT)

private_root = Path(settings.PRIVATE_MEDIA_ROOT)


private_directories = [
    'institute/signatures',
    'institute/seals',
]


# Check Destination Conflicts

for directory in private_directories:

    source = public_root / directory

    destination = private_root / directory

    if source.exists() and destination.exists():

        raise RuntimeError(
            f'Destination already exists: {destination}. '
            'Check existing files before continuing.'
        )


# Move Private Directories

for directory in private_directories:

    source = public_root / directory

    destination = private_root / directory

    if not source.exists():

        print(f'No public directory found: {directory}')

        continue

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    shutil.move(
        str(source),
        str(destination)
    )

    print(f'Protected directory: {directory}')


print('Private media migration completed.')
