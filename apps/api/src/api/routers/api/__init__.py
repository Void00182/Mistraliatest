"""The HTTP API mounted at ``/api``.

The Apps gateway authenticates visitors before these routes are reached. The declaration is
explicit so route discovery does not mistake it for an omitted access rule.
"""

from fastapi import params

dependencies: tuple[params.Depends, ...] = ()
