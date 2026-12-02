from invenio_rdm_records.requests import CommunitySubmission
from invenio_rdm_records.services.permissions import RDMRequestsPermissionPolicy
from invenio_records_permissions.generators import SystemProcess
from invenio_requests.services.generators import Creator, Receiver

from invenio_curations.requests.curation import CurationRequest
from invenio_curations.services.generators import (
    IfCurationRequestAccepted,
    IfCurationRequestBasedExists,
    IfRequestTypes,
    TopicPermission,
)

from chicago_invenio.config.community_submission_owner import (
    CommunitySubmissionDraftManagers,
)


class CurationRDMRequestsPermissionPolicy(RDMRequestsPermissionPolicy):
    """Customized permission policy for sane handling of curation requests."""

    curation_request_record_review = IfRequestTypes(
        [CurationRequest],
        then_=[TopicPermission(permission_name="can_review")],
        else_=[],
    )

    # The community submission request's creator is always the record owner
    # (see community_submission_owner.py). Whoever else can manage the draft, and
    # so can select its community, may still change, delete or submit the request
    # before it is submitted, as its creator could.
    community_submission_draft_manager = CommunitySubmissionDraftManagers()

    # Only allow community-submission requests to be accepted after the rdm-curation request has been accepted.
    # If no curation request exists at all (e.g. imported records), fall through to standard acceptance.
    can_action_accept = [
        IfRequestTypes(
            request_types=[CommunitySubmission],
            then_=[
                IfCurationRequestBasedExists(
                    then_=[
                        IfCurationRequestAccepted(
                            then_=RDMRequestsPermissionPolicy.can_action_accept,
                            else_=[],
                        )
                    ],
                    else_=RDMRequestsPermissionPolicy.can_action_accept,
                )
            ],
            else_=RDMRequestsPermissionPolicy.can_action_accept,
        )
    ]

    # Update can read and can comment with new states
    can_read = [
        # Have to explicitly check the request type and circumvent using status, as creator/receiver will add a query filter where one entity must be the user.
        IfRequestTypes(
            [CurationRequest],
            then_=[
                Creator(),
                Receiver(),
                TopicPermission(permission_name="can_review"),
                SystemProcess(),
            ],
            else_=RDMRequestsPermissionPolicy.can_read,
        ),
        community_submission_draft_manager,
    ]

    can_update = RDMRequestsPermissionPolicy.can_update + [
        community_submission_draft_manager
    ]
    can_action_delete = RDMRequestsPermissionPolicy.can_action_delete + [
        community_submission_draft_manager
    ]

    can_create_comment = can_read

    # Update submit to also allow record reviewers/managers for curation requests
    can_action_submit = RDMRequestsPermissionPolicy.can_action_submit + [
        curation_request_record_review,
        community_submission_draft_manager,
    ]
    # Add new actions
    can_action_review = RDMRequestsPermissionPolicy.can_action_accept
    can_action_critique = RDMRequestsPermissionPolicy.can_action_accept

    can_action_resubmit = can_action_submit
    can_action_pending_resubmission = can_action_resubmit
