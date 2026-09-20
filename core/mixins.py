import uuid

from django.db import models


class UuidMixin(models.Model):
    """UUIDv7 primary key, generated in the application.

    Uniqueness comes from the 74 random bits, so concurrent writers need no
    coordination. The 48-bit millisecond prefix keeps ids time-ordered, so index
    locality and `-id` tie-breaks on time-ordered queries hold.

    Generated in Python rather than by the database so an id exists before INSERT,
    which object graphs built in one `save()` pass rely on.
    """

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid7,
    )

    class Meta:
        abstract = True
