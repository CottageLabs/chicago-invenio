"""Tests for chicago_invenio.files (X-Accel-Redirect downloads).

The path tests are adapted from NYU's tests for the same fix
(https://github.com/nyudlts/ultraviolet/pull/301, tests/xsendfile/). These
need only a bare Flask app, not a database or search, so they run with:

    pytest tests/test_xaccel_files.py

End-to-end checks (permissions on restricted files, download stats, the real
nginx location) aren't covered here; see the PR description.
"""

from datetime import datetime

import pytest
from flask import Flask

from chicago_invenio.files import (
    XAccelFileStorage,
    local_path_from_uri,
    resolve_redirect_path,
)

DATA = "/opt/invenio/var/instance/data"
LOCATIONS = {DATA + "/": "/_xaccel/files/"}
CHECKSUM = "md5:0123456789abcdef0123456789abcdef"

# ---------------------------------------------------------------------------
# Path handling
# ---------------------------------------------------------------------------

NESTED = {
    "/mnt/content": "/mnt/content/",
    "/mnt/content1": "/mnt/u/content1/",
    "/mnt/test_dir": "/mnt/test_dir/",
}


@pytest.mark.parametrize(
    "path, expected",
    [
        (DATA + "/f5/ab/0e4d-061b/data", "/_xaccel/files/f5/ab/0e4d-061b/data"),
        ("/mnt/content/d6/5e/abc/data", "/mnt/content/d6/5e/abc/data"),
        ("/mnt/content1/d6/5e/abc/data", "/mnt/u/content1/d6/5e/abc/data"),
    ],
)
def test_each_location_is_mapped(path, expected):
    locations = dict(NESTED, **LOCATIONS)
    assert resolve_redirect_path(path, locations) == expected


def test_sibling_directory_is_not_matched_by_prefix():
    """/mnt/content1/... must not be mapped as if it were under /mnt/content."""
    result = resolve_redirect_path("/mnt/content1/d6/abc/data", NESTED)
    assert result == "/mnt/u/content1/d6/abc/data"
    assert resolve_redirect_path("/mnt/contentX/a/data", NESTED) is None


def test_directory_itself_is_not_mapped():
    assert resolve_redirect_path("/mnt/content", NESTED) is None
    assert resolve_redirect_path(DATA, LOCATIONS) is None


def test_longest_directory_wins_when_nested():
    locations = {"/mnt/content": "/a/", "/mnt/content/big": "/b/"}
    assert resolve_redirect_path("/mnt/content/big/x/data", locations) == "/b/x/data"
    assert resolve_redirect_path("/mnt/content/x/data", locations) == "/a/x/data"


def test_trailing_slashes_are_optional():
    assert resolve_redirect_path("/data/x/y", {"/data": "/files"}) == "/files/x/y"
    assert resolve_redirect_path("/data/x/y", {"/data/": "/files/"}) == "/files/x/y"


def test_redirect_is_url_quoted():
    assert (
        resolve_redirect_path("/data/a b/ü?#", {"/data": "/files/"})
        == "/files/a%20b/%C3%BC%3F%23"
    )


@pytest.mark.parametrize(
    "uri, expected",
    [
        ("/mnt/content/d6/5e/abc/data", "/mnt/content/d6/5e/abc/data"),
        ("/mnt/content//d6/5e/abc/data", "/mnt/content/d6/5e/abc/data"),
        ("//mnt/content/d6/abc/data", "/mnt/content/d6/abc/data"),
        ("file:///mnt/content/d6/abc/data", "/mnt/content/d6/abc/data"),
        ("/mnt/content/d6/../d7/abc/data", "/mnt/content/d7/abc/data"),
    ],
)
def test_local_path_is_normalised(uri, expected):
    assert local_path_from_uri(uri) == expected


def test_non_local_uri_is_rejected():
    with pytest.raises(ValueError):
        local_path_from_uri("s3://bucket/d6/abc/data")


def test_path_outside_storage_is_not_mapped():
    path = local_path_from_uri(DATA + "/../../etc/passwd")
    assert path == "/opt/invenio/var/etc/passwd"
    assert resolve_redirect_path(path, LOCATIONS) is None


@pytest.mark.parametrize(
    "locations",
    [
        {"opt/invenio/data": "/files/"},  # relative storage directory
        {"/opt/invenio/data": "files/"},  # prefix without a leading /
        {None: "/files/"},
    ],
)
def test_bad_mapping_is_rejected(locations):
    with pytest.raises(ValueError):
        resolve_redirect_path("/opt/invenio/data/x", locations)


# ---------------------------------------------------------------------------
# send_file
# ---------------------------------------------------------------------------


@pytest.fixture()
def app():
    app = Flask(__name__)
    app.config.update(
        SEND_FILE_MAX_AGE_DEFAULT=300,
        CHICAGO_FILES_XACCEL_LOCATIONS=LOCATIONS,
    )
    return app


@pytest.fixture()
def stored(tmp_path):
    """A real file outside the mapped storage directory, for fallback tests."""

    def make(size):
        path = tmp_path / "ab" / "cd" / "data"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x" * size)
        return str(path)

    return make


def storage(fileurl, size=3_000_000):
    return XAccelFileStorage(fileurl, size=size, modified=datetime(2026, 11, 1, 12))


def streamed_headers(app, fileurl, size, **kwargs):
    """Headers of the same download with X-Accel turned off."""
    app.config["CHICAGO_FILES_XACCEL_LOCATIONS"] = {}
    try:
        with app.test_request_context():
            response = storage(fileurl, size).send_file(**kwargs)
            response.close()
            return dict(response.headers)
    finally:
        app.config["CHICAGO_FILES_XACCEL_LOCATIONS"] = LOCATIONS


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(filename="thesis.pdf", restricted=False, as_attachment=True),
        dict(filename="thesis.pdf", restricted=True, as_attachment=False),
        dict(filename="evil.html", restricted=False, as_attachment=False),
        dict(filename="Ñandú thesis.pdf", restricted=False, as_attachment=True),
        dict(filename="data.bin", restricted=False, mimetype="application/x-foo"),
    ],
)
def test_headers_match_a_streamed_download(app, stored, kwargs):
    """Apart from the body and Content-Length, nginx gets the same headers."""
    fileurl = stored(10)
    expected = streamed_headers(app, fileurl, 10, checksum=CHECKSUM, **kwargs)
    expected.pop("Content-Length")
    app.config["CHICAGO_FILES_XACCEL_LOCATIONS"] = {
        fileurl.rsplit("/ab/", 1)[0]: "/_xaccel/files/"
    }
    with app.test_request_context():
        response = storage(fileurl, 10).send_file(checksum=CHECKSUM, **kwargs)
    headers = dict(response.headers)
    assert headers.pop("X-Accel-Redirect") == "/_xaccel/files/ab/cd/data"
    assert "Content-Length" not in headers
    # Expires is "now + max-age", so it can differ by a second.
    assert ("Expires" in headers) == ("Expires" in expected)
    headers.pop("Expires", None)
    expected.pop("Expires", None)
    # Werkzeug adds Date when handling a conditional request; nginx adds its own.
    expected.pop("Date", None)
    assert headers == expected
    assert b"".join(response.response) == b""


def test_html_is_served_as_plain_text_with_security_headers(app):
    with app.test_request_context():
        response = storage(DATA + "/ab/cd/data").send_file("evil.html")
    assert response.mimetype == "text/plain"
    assert response.headers["Content-Security-Policy"] == "default-src 'none';"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Content-Disposition"] == "inline"


def test_range_request_is_left_to_nginx(app):
    """The app mustn't answer 206 or 416 itself: nginx has the file."""
    headers = {"Range": "bytes=100-199"}
    with app.test_request_context(headers=headers):
        response = storage(DATA + "/ab/cd/data").send_file("thesis.pdf")
    assert response.status_code == 200
    assert "Content-Range" not in response.headers


def test_disabled_streams_through_uwsgi(app, stored):
    fileurl = stored(10)
    app.config["CHICAGO_FILES_XACCEL_LOCATIONS"] = {}
    with app.test_request_context():
        response = storage(fileurl, 10).send_file("thesis.pdf")
        assert "X-Accel-Redirect" not in response.headers
        assert b"".join(response.response) == b"x" * 10
        response.close()


@pytest.mark.parametrize("size", [10, 200_000])
def test_unmapped_file_streams_and_logs_a_warning(app, stored, caplog, size):
    """A file outside the mapped locations still downloads, whatever its size."""
    fileurl = stored(size)  # under tmp_path, not under DATA
    with app.test_request_context():
        response = storage(fileurl, size).send_file("thesis.pdf")
        assert "X-Accel-Redirect" not in response.headers
        assert b"".join(response.response) == b"x" * size
        response.close()
    warnings = [r for r in caplog.records if r.levelname == "WARNING"]
    assert len(warnings) == 1
    assert warnings[0].getMessage().startswith("X-Accel fallback:")
    assert fileurl in warnings[0].getMessage()


def test_bad_mapping_streams_and_logs_a_warning(app, stored, caplog):
    fileurl = stored(10)
    app.config["CHICAGO_FILES_XACCEL_LOCATIONS"] = {"relative/path": "/files/"}
    with app.test_request_context():
        response = storage(fileurl, 10).send_file("thesis.pdf")
        assert "X-Accel-Redirect" not in response.headers
        response.close()
    assert "X-Accel fallback:" in caplog.text
