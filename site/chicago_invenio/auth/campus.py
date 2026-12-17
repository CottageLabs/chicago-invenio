"""Campus-only access for users who log in via University of Chicago SSO (CNET).

Users are granted the ``campus-access`` action the first time they log in
through the CNET SSO remote app. The record permission policy uses it to let them
read files that are restricted on otherwise public records.

The grant is made by the remote app's ``setup`` signup handler. invenio-oauthclient
calls it after the user is logged in and their RemoteAccount for the CNET client
is stored, but only while that RemoteAccount has no ``extra_data``. Setting
``extra_data`` marks the account as set up, so each user is granted access once:
access an administrator removes with ``invenio access`` is not granted again on
the user's next login.
"""

from datetime import UTC, datetime

from invenio_access import action_factory
from invenio_access.models import ActionUsers
from invenio_db import db
from invenio_records_permissions.generators import Generator

campus_access_action = action_factory("campus-access")


def grant_campus_access(user):
    """Grant campus access to ``user``, unless they have been granted or denied it.

    Returns whether access was granted.
    """
    decided = (
        ActionUsers.query_by_action(campus_access_action)
        .filter(ActionUsers.user_id == user.id)
        .first()
    )
    if decided is not None:
        return False
    db.session.add(ActionUsers.allow(campus_access_action, user_id=user.id))
    return True


def account_setup_handler(remote, token, resp):
    """Grant campus access on a user's first login via CNET SSO.

    The ``setup`` signup handler of the CNET remote app. Marks the RemoteAccount
    as set up so the handler isn't called again. invenio-oauthclient commits the
    session afterwards.
    """
    remote_account = token.remote_account
    with db.session.begin_nested():
        grant_campus_access(remote_account.user)
        remote_account.extra_data = {
            "campus_access_set_up": datetime.now(UTC).isoformat()
        }


class CampusUser(Generator):
    """Allows users with campus access, except while an embargo is active.

    InvenioRDM enforces embargoes only through the restricted access level, which
    is set to public when the embargo is lifted. Without this check, campus users
    would read embargoed files on records with public metadata.
    """

    def needs(self, record=None, **kwargs):
        """Enabling needs."""
        if record is not None and record.access.embargo.active:
            return []
        return [campus_access_action]
