from urllib.parse import quote

from django.conf import settings
from storages.backends.s3 import S3Storage
from botocore.config import Config


class SupabaseStorage(S3Storage):

    def __init__(self, **kwargs):
        kwargs['client_config'] = Config(
            signature_version='s3v4',
            s3={'addressing_style': 'path'},
            request_checksum_calculation='when_required',
            response_checksum_validation='when_required',
        )
        super().__init__(**kwargs)


class PublicCloudStorage(SupabaseStorage):

    def url(self, name, *args, **kwargs):
        return (
            f'{settings.SUPABASE_URL}/storage/v1/object/public/'
            f'{quote(self.bucket_name, safe="")}/{quote(name, safe="/")}'
        )


class PrivateCloudStorage(SupabaseStorage):

    def url(self, name, *args, **kwargs):
        return settings.PRIVATE_MEDIA_URL + quote(name, safe='/')
