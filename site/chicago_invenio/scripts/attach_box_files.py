"""Attach PDFs from Box to already-published, metadata-only records.

For records created with "import_ss.py --metadata-only". Each PDF is matched by its file
name (T-17666.pdf -> T-17666) against a list of publication numbers, and then to a record
through the results file(s) written by import_ss.py. The file keeps its Box name.

The PDF is added to the existing record: same record id, no new version. Invenio normally
locks the files of a published record, so that lock is lifted inside this process only.

A PDF is skipped, and the reason logged, when:
    - its name isn't a publication number in --id-list
    - its publication number is in --skip-list
    - another PDF in the folder has the same publication number
    - the record is unknown, deleted, already has files, or has an unpublished draft edit

Records that already have files are skipped, so the script can safely be run again, e.g.
after the Box developer token has expired (they last 60 minutes).

By default this is a dry run: it checks every PDF and record and changes nothing.
Pass --yes to attach the files.

Reading from Box needs the Box SDK (pip install box-sdk-gen).

Run it from the repository root, with python and not "invenio shell":

        $ export BOX_DEVELOPER_TOKEN=<token>
        $ pipenv run python site/chicago_invenio/scripts/attach_box_files.py \\
            --box-folder <folder id, the number in the Box folder's URL> \\
            --id-list anthropology_ids_306.txt \\
            --skip-list anthr_files_skip.txt \\
            --results import_ss_results_9214989.csv \\
            [--limit <n>] [--yes]

If the server can't reach Box, or the SDK can't be installed there, copy the PDFs to it
and use --local-dir <directory> instead of --box-folder.
"""
import csv
import hashlib
import logging
import os
import re
import sys
import tempfile
from collections import defaultdict
from contextlib import contextmanager
from types import SimpleNamespace

import click
from invenio_access.permissions import system_identity
from invenio_app.factory import create_app
from invenio_pidstore.errors import PIDDoesNotExistError
from invenio_rdm_records.proxies import current_rdm_records_service as service
from invenio_rdm_records.records.api import RDMRecord
from sqlalchemy.exc import NoResultFound

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("attach_box_files")
logger.setLevel(logging.INFO)

CHUNK_SIZE = 1024 * 1024


class BoxAuthError(Exception):
    """The Box token is missing, wrong or expired."""


def normalize(pub_number):
    """AAIT-00038 / T-00038 / t00038 -> T00038 (same rule as import_ss.py)."""
    return re.sub(r"[^0-9A-Z]", "", re.sub(r"^AAI", "", pub_number.strip().upper()))


def read_ids(path):
    with open(path, encoding="utf-8-sig") as f:
        return {normalize(line) for line in f if line.strip()}


def read_results(paths):
    """Map publication numbers to record ids."""
    record_ids = {}
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                key, record_id = normalize(row["pub_number"]), row["record_id"]
                if record_ids.setdefault(key, record_id) != record_id:
                    raise click.ClickException(
                        f"{row['pub_number']} has two records in the results files: {record_ids[key]}, {record_id}"
                    )
    return record_ids


def digest_of(path, digest):
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ==================== FILE SOURCES ====================

class LocalSource:
    def __init__(self, directory):
        self.directory = directory

    def list_files(self):
        return [
            SimpleNamespace(name=entry.name, path=entry.path)
            for entry in os.scandir(self.directory) if entry.is_file()
        ]

    def fetch(self, item, tmp_dir):
        return item.path


class BoxSource:
    def __init__(self, folder_id, token):
        # Imported here so that --local-dir works without the Box SDK installed
        from box_sdk_gen import BoxClient, BoxDeveloperTokenAuth
        self.folder_id = folder_id
        self.client = BoxClient(auth=BoxDeveloperTokenAuth(token=token))

    @staticmethod
    @contextmanager
    def _token_errors():
        """Turn the SDK's errors about a rejected token into BoxAuthError."""
        from box_sdk_gen import BoxAPIError, BoxSDKError
        try:
            yield
        except BoxSDKError as e:
            # The SDK tries to refresh the token on a 401, which developer tokens don't support
            status = e.response_info.status_code if isinstance(e, BoxAPIError) else None
            if status == 401 or "token has expired" in e.message:
                raise BoxAuthError("Box rejected the token: it is wrong or has expired") from e
            raise

    def list_files(self):
        items, marker = [], None
        while True:
            with self._token_errors():
                page = self.client.folders.get_folder_items(
                    self.folder_id, usemarker=True, marker=marker, limit=1000, fields=["id", "type", "name", "sha1"]
                )
            items += [item for item in page.entries if item.type == "file"]
            marker = page.next_marker
            if not marker:
                return items

    def fetch(self, item, tmp_dir):
        path = os.path.join(tmp_dir, "download.pdf")
        with self._token_errors(), open(path, "wb") as f:
            self.client.downloads.download_file_to_output_stream(item.id, f)
        if digest_of(path, hashlib.sha1()) != item.sha_1:
            raise ValueError(f"Download of {item.name} is incomplete or damaged (checksum mismatch)")
        return path


# ==================== MATCHING ====================

def match_files(items, wanted, skip, record_ids):
    """Split the files into (key, item, record_id) matches and (name, reason) skips."""
    by_key, skipped = defaultdict(list), []
    for item in sorted(items, key=lambda i: i.name):
        stem, extension = os.path.splitext(item.name)
        key = normalize(stem)
        if extension.lower() != ".pdf":
            skipped.append((item.name, "not a PDF"))
        elif key in skip:
            skipped.append((item.name, "in the skip list"))
        elif key not in wanted:
            skipped.append((item.name, "not in the id list"))
        elif key not in record_ids:
            skipped.append((item.name, "no record in the results files"))
        else:
            by_key[key].append(item)

    matches = []
    for key, found in by_key.items():
        if len(found) > 1:
            skipped += [(item.name, "several PDFs with this publication number") for item in found]
        else:
            matches.append((key, found[0], record_ids[key]))
    return matches, skipped


def why_not_attachable(record_id):
    """Return why files can't be added to the record, or None if they can."""
    try:
        record = RDMRecord.pid.resolve(record_id)
    except (PIDDoesNotExistError, NoResultFound):
        return "record not found"
    except Exception as e:  # e.g. redirected or deleted PIDs
        return f"record can't be read: {type(e).__name__}"
    if record.deletion_status.is_deleted:
        return "record is deleted"
    if record.files.enabled or len(record.files):
        return "record already has files"
    if record.has_draft:
        return "record has an unpublished draft edit"
    return None


# ==================== ATTACHING ====================

def is_pdf(path):
    with open(path, "rb") as f:
        return b"%PDF-" in f.read(1024)


def attach(record_id, name, path):
    """Add the file to the published record and publish the edit."""
    if not is_pdf(path):
        raise ValueError(f"{name} is not a valid PDF")

    draft = service.edit(system_identity, record_id)
    try:
        data = draft.data
        data["files"] = {"enabled": True}
        # This reports "missing uploaded files" until the upload below; publish() validates again
        service.update_draft(system_identity, record_id, data)

        files = service.draft_files
        files.init_files(system_identity, record_id, data=[{"key": name}])
        with open(path, "rb") as f:
            files.set_file_content(system_identity, record_id, name, f)
        files.commit_file(system_identity, record_id, name)
        service.publish(system_identity, record_id)
    except Exception:
        # Discard the edit; the published record is unchanged
        try:
            service.delete_draft(system_identity, record_id)
        except Exception as e:
            logger.error("Could not discard the draft edit of %s: %s", record_id, e)
        raise

    record = RDMRecord.pid.resolve(record_id)
    stored = record.files[name].file.checksum if name in record.files else None
    if stored != f"md5:{digest_of(path, hashlib.md5())}":
        raise ValueError(f"{record_id} was published, but the checksum of {name} is wrong: {stored}")


@click.command()
@click.option("--box-folder", help="ID of the Box folder holding the PDFs (the number in its URL)")
@click.option("--local-dir", type=click.Path(exists=True, file_okay=False), help="Read the PDFs from here, not Box")
@click.option("--id-list", required=True, type=click.Path(exists=True), help="Publication numbers, one per line")
@click.option("--skip-list", type=click.Path(exists=True), help="Publication numbers to leave out, one per line")
@click.option("--results", "results_paths", required=True, multiple=True, type=click.Path(exists=True),
              help="Results CSV from import_ss.py; repeat for several")
@click.option("--limit", type=click.IntRange(min=1), help="Attach at most this many files")
@click.option("--yes", "confirm", is_flag=True, help="Attach the files (default: dry run)")
def main(box_folder, local_dir, id_list, skip_list, results_paths, limit, confirm):
    """Attach PDFs from Box to published metadata-only records."""
    if bool(box_folder) == bool(local_dir):
        raise click.UsageError("Give either --box-folder or --local-dir.")
    if box_folder:
        token = os.environ.get("BOX_DEVELOPER_TOKEN")
        if not token:
            raise click.ClickException("Set the BOX_DEVELOPER_TOKEN environment variable.")
        source = BoxSource(box_folder, token)
    else:
        source = LocalSource(local_dir)

    skip = read_ids(skip_list) if skip_list else set()
    wanted = read_ids(id_list)
    try:
        items = source.list_files()
    except BoxAuthError as e:
        raise click.ClickException(str(e))
    matches, skipped = match_files(items, wanted, skip, read_results(results_paths))
    without_pdf = sorted(wanted - skip - {normalize(os.path.splitext(item.name)[0]) for item in items})

    attached, failed = 0, []
    app = create_app()
    # Let an edit of a published record change its files, in this process only
    app.config["RDM_LOCK_EDIT_PUBLISHED_FILES"] = lambda *args, **kwargs: False

    with app.app_context():
        for _, item, record_id in matches:
            if limit and attached >= limit:
                logger.info("Reached the limit of %s files", limit)
                break
            reason = why_not_attachable(record_id)
            if reason:
                skipped.append((item.name, f"{reason} ({record_id})"))
                continue
            if not confirm:
                logger.info("Would attach %s to %s", item.name, record_id)
                attached += 1
                continue
            try:
                with tempfile.TemporaryDirectory() as tmp_dir:
                    attach(record_id, item.name, source.fetch(item, tmp_dir))
                attached += 1
                logger.info("Attached %s to %s", item.name, record_id)
            except BoxAuthError as e:
                failed.append((item.name, record_id))
                logger.error("%s. Stopping: get a new token and run the script again.", e)
                break
            except Exception as e:
                failed.append((item.name, record_id))
                logger.exception("Failed to attach %s to %s: %s", item.name, record_id, e)

    for name, reason in skipped:
        logger.info("Skipped %s: %s", name, reason)
    for key in without_pdf:
        logger.warning("No PDF found for %s", key)
    for name, record_id in failed:
        logger.error("Failed: %s (%s)", name, record_id)
    logger.info(
        "%s: %s files found, %s %s, %s skipped, %s failed, %s ids without a PDF",
        "DONE" if confirm else "DRY RUN, nothing changed", len(items), attached,
        "attached" if confirm else "would be attached", len(skipped), len(failed), len(without_pdf),
    )
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
