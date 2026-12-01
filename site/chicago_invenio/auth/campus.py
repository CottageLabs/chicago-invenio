"""Campus-only access for users who logged in via University of Chicago SSO (CNET).

Users who have logged in through the CNET SSO remote app get the ``campus_user``
need, which the record permission policy uses to grant access to files that are
restricted on otherwise public records.

An SSO login is recognised by the user's RemoteAccount for the CNET OAuth client.
The ``chi`` remote app has no ``setup`` signup handler, so invenio-oauthclient
never stores a UserIdentity for it (users are matched by email on each login);
the RemoteAccount, created by the token setter on every SSO login, is the record
that does exist.
"""

from flask import current_app
from flask_login import current_user
from invenio_access.permissions import SystemRoleNeed
from invenio_oauthclient.models import RemoteAccount
from invenio_records_permissions.generators import Generator

# External method returned by the CNET SSO info handler
CHI_SSO_METHOD = "chi_sso"

campus_user = SystemRoleNeed("campus_user")


def load_campus_user_on_identity_loaded(sender, identity):
    """Add the campus_user need to users who have logged in via CNET SSO."""
    if not current_user.is_authenticated:
        return

    client_id = current_app.config.get("CHI_OAUTH_CLIENT_ID")
    if not client_id:
        # SSO is not configured on this instance
        return

    if RemoteAccount.get(current_user.id, client_id) is not None:
        identity.provides.add(campus_user)


class CampusUser(Generator):
    """Allows users who logged in via CNET SSO."""

    def needs(self, **kwargs):
        """Enabling needs."""
        return [campus_user]
