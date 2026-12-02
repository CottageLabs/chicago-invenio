"""Make the record owner the creator of a record's community submission request.

InvenioRDM sets a request's creator to whoever creates it. The community
submission request is created when a community is selected on a draft, so if an
admin or a user the draft is shared with at "manage" level selects it, they
become the creator: they then receive the request's notifications, and the owner
cannot see or act on it. This component replaces the creator with the draft's
owner.
"""

from invenio_pidstore.errors import PIDDoesNotExistError
from invenio_rdm_records.proxies import current_rdm_records_service
from invenio_rdm_records.requests import CommunitySubmission
from invenio_records_permissions.generators import Generator
from invenio_records_resources.services.records.components import ServiceComponent
from invenio_requests.services.requests.components import EntityReferencesComponent
from invenio_requests.services.requests.config import RequestsServiceConfig


class CommunitySubmissionOwnerComponent(ServiceComponent):
    """Set the creator of community submission requests to the record owner.

    Must run after EntityReferencesComponent, which sets the creator and topic.
    """

    def create(self, identity, data=None, record=None, **kwargs):
        """Replace the creator with the owner of the topic draft."""
        if record is None or record.type.type_id != CommunitySubmission.type_id:
            return

        draft = record.topic.resolve()
        owner = draft.parent.access.owned_by
        owner_ref = owner.dump() if owner else None
        # Records without an owner (e.g. created by the system) keep the creator
        if owner_ref:
            # dump() gives the user id as an int; request references are strings
            record.created_by = {k: str(v) for k, v in owner_ref.items()}


class CommunitySubmissionDraftManagers(Generator):
    """Allows those who can manage the draft of a not yet submitted submission request.

    Selecting or changing a draft's community creates or deletes this request, so
    anyone who can manage the draft (the owner, users it is shared with at "manage"
    level, admins) must be able to act on it while its creator is the owner rather
    than themselves.
    """

    def needs(self, request=None, **kwargs):
        """Enabling needs."""
        if (
            request is None
            or request.status != "created"
            or request.type.type_id != CommunitySubmission.type_id
        ):
            return []
        try:
            draft = request.topic.resolve()
        except PIDDoesNotExistError:
            return []
        policy_cls = current_rdm_records_service.config.permission_policy_cls
        return policy_cls("manage", record=draft).needs


def _requests_service_components():
    """The default requests service components, plus the owner component."""
    # Read the FromConfig descriptor itself: accessing the attribute needs an app
    components = list(RequestsServiceConfig.__dict__["components"].default)
    position = components.index(EntityReferencesComponent) + 1
    components.insert(position, CommunitySubmissionOwnerComponent)
    return components


REQUESTS_SERVICE_COMPONENTS = _requests_service_components()
