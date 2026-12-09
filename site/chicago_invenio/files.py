"""Hand file downloads to nginx with X-Accel-Redirect.

By default every file download streams through a uwsgi worker, which then can't
serve anything else until the transfer ends. A bulk harvest of large PDFs can
occupy every worker for minutes at a time (8 Dec 2026: p95 latency ~17 s).

With ``CHICAGO_FILES_XACCEL_LOCATIONS`` set, Flask still does everything up to
the transfer: permission checks, the download stats event, and the response
headers. It then returns an empty response with an ``X-Accel-Redirect`` header,
and nginx sends the file itself from an ``internal`` location that maps to the
same storage directory. nginx also handles Range and conditional requests.

Upstream issue: https://github.com/inveniosoftware/invenio-files-rest/issues/274
(``FILES_REST_XSENDFILE_ENABLED`` only applies to the legacy files-rest views,
not to the RDM record file routes). This module is meant to be removed once an
upstream fix is in the InvenioRDM release we run.

The path handling follows NYU's version of the same
fix (https://github.com/nyudlts/ultraviolet/pull/301), which patches
``Transfer.send_file`` instead. Doing it in the storage class needs no
monkeypatching, and building the headers with invenio-files-rest's own
``send_stream`` keeps them identical to a streamed download.
"""

import posixpath
from io import BytesIO
from urllib.parse import quote, urlsplit

from flask import current_app
from invenio_files_rest.helpers import send_stream
from invenio_files_rest.storage import PyFSFileStorage, pyfs_storage_factory


def local_path_from_uri(uri):
    """Return the normalised filesystem path for a local file URI.

    Accepts plain paths and ``file://`` URIs; raises ``ValueError`` for
    anything else (e.g. ``s3://``).
    """
    if "://" in uri:
        parts = urlsplit(uri)
        if parts.scheme != "file":
            raise ValueError(f"Not a local file URI: {uri}")
        path = parts.path
    else:
        path = uri
    # Collapse a leading '//' too: POSIX normpath deliberately keeps it.
    return posixpath.normpath("/" + path.lstrip("/"))


def resolve_redirect_path(path, locations):
    """Map a normalised filesystem path to its nginx internal URI, or None.

    :param path: Output of :func:`local_path_from_uri`.
    :param locations: Mapping of storage directory to nginx internal URL
        prefix, e.g. ``{"/opt/invenio/var/instance/data": "/_xaccel/files/"}``.
        Trailing slashes are optional on both.

    Directories match on whole path components (``/data`` doesn't match
    ``/data1/...``), and the longest one wins when they are nested. The
    directory itself (not a file in it) is never mapped. Raises ``ValueError``
    for a mapping that isn't made of absolute paths.
    """
    roots = []
    for root, prefix in (locations or {}).items():
        if not (isinstance(root, str) and root.startswith("/")):
            raise ValueError(f"Storage directory {root!r} must be an absolute path")
        if not (isinstance(prefix, str) and prefix.startswith("/")):
            raise ValueError(f"nginx prefix {prefix!r} for {root} must start with /")
        roots.append((posixpath.normpath(root), prefix))
    roots.sort(key=lambda item: len(item[0]), reverse=True)

    for root, prefix in roots:
        if not path.startswith(root.rstrip("/") + "/"):
            continue
        relative = posixpath.relpath(path, root)
        if relative.startswith(".."):
            return None
        return prefix.rstrip("/") + "/" + quote(relative)
    return None


class XAccelFileStorage(PyFSFileStorage):
    """Local file storage whose downloads are sent by nginx."""

    def send_file(
        self,
        filename,
        mimetype=None,
        restricted=True,
        checksum=None,
        trusted=False,
        chunk_size=None,
        as_attachment=False,
    ):
        """Send the file, via nginx when its location is mapped."""

        def stream():
            return super(XAccelFileStorage, self).send_file(
                filename,
                mimetype=mimetype,
                restricted=restricted,
                checksum=checksum,
                trusted=trusted,
                chunk_size=chunk_size,
                as_attachment=as_attachment,
            )

        locations = current_app.config.get("CHICAGO_FILES_XACCEL_LOCATIONS")
        if not locations:
            return stream()

        try:
            redirect_url = resolve_redirect_path(
                local_path_from_uri(self.fileurl), locations
            )
            if redirect_url is None:
                raise ValueError(f"No X-Accel location is mapped for {self.fileurl}")
        except ValueError as e:
            # Stream it as before: slower, but the download still works. The
            # message is fixed text so a CloudWatch metric filter can count it.
            current_app.logger.warning(
                "X-Accel fallback: streaming through uwsgi instead: %s", e
            )
            return stream()

        md5_checksum = None
        if checksum:
            algo, value = checksum.split(":", 1)
            if algo == "md5":
                md5_checksum = value

        # Build the headers exactly as a normal download would (security
        # headers, sanitised MIME type, Content-Disposition, Cache-Control,
        # ETag), but with an empty body. Conditional and Range handling is left
        # to nginx, which serves the real file.
        response = send_stream(
            BytesIO(b""),
            filename,
            self._size,
            self._modified,
            mimetype=mimetype,
            restricted=restricted,
            etag=checksum,
            content_md5=md5_checksum,
            trusted=trusted,
            as_attachment=as_attachment,
            conditional=False,
        )
        # nginx sets the real Content-Length for the file (or range) it sends.
        response.headers.pop("Content-Length", None)
        response.headers["X-Accel-Redirect"] = redirect_url
        return response


def storage_factory(**kwargs):
    """Storage factory for ``FILES_REST_STORAGE_FACTORY``."""
    return pyfs_storage_factory(filestorage_class=XAccelFileStorage, **kwargs)
