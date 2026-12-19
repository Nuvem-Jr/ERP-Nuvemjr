# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

"""Lightweight client for Buffer's GraphQL API and tus media upload service."""

import base64
from datetime import datetime, timezone
import logging
from urllib.parse import urlparse

import requests

from odoo.exceptions import UserError

from odoo.addons.social_media_base.exceptions import SocialCredentialsError

_logger = logging.getLogger(__name__)

BUFFER_API_URL = "https://api.buffer.com"
BUFFER_UPLOAD_URL = "https://uploads.buffer.com/uploads"
DEFAULT_TIMEOUT = 30
UPLOAD_TIMEOUT = 120
MAX_SINGLE_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB (Buffer tus single-request limit)

QUERY_ORGANIZATIONS = """
query GetOrganizations {
  account {
    organizations {
      id
      name
    }
  }
}
"""

QUERY_CHANNELS = """
query GetChannels($input: ChannelsInput!) {
  channels(input: $input) {
    id
    name
    displayName
    service
    avatar
    externalLink
  }
}
"""

MUTATION_CREATE_POST = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    __typename
    ... on PostActionSuccess {
      post {
        id
        text
        status
        dueAt
        sentAt
        externalLink
      }
    }
    ... on MutationError {
      message
    }
  }
}
"""

QUERY_POST = """
query GetPost($input: PostInput!) {
  post(input: $input) {
    id
    text
    status
    dueAt
    sentAt
    externalLink
  }
}
"""

QUERY_POSTS_WITH_METRICS = """
query GetChannelPostsWithMetrics($first: Int!, $after: String, $input: PostsInput!) {
  posts(first: $first, after: $after, input: $input) {
    edges {
      node {
        id
        text
        status
        dueAt
        sentAt
        externalLink
        channelId
        assets {
          id
          thumbnail
          mimeType
          source
        }
        metrics {
          type
          name
          value
          unit
        }
        metricsUpdatedAt
      }
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
"""

QUERY_POSTS_BASIC = """
query GetChannelPostsBasic($first: Int!, $after: String, $input: PostsInput!) {
  posts(first: $first, after: $after, input: $input) {
    edges {
      node {
        id
        text
        status
        dueAt
        sentAt
        externalLink
        channelId
        assets {
          id
          thumbnail
          mimeType
          source
        }
      }
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
"""

MUTATION_DELETE_POST = """
mutation DeletePost($input: DeletePostInput!) {
  deletePost(input: $input) {
    __typename
    ... on DeletePostSuccess {
      id
    }
    ... on MutationError {
      message
    }
  }
}
"""


def parse_buffer_datetime(value):
    """Parse an ISO-8601 Buffer timestamp into a naive UTC ``datetime`` or ``None``."""
    if not value:
        return None
    raw = str(value).strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def parse_post_metrics(metrics_list):
    """Normalize Buffer's ``Post.metrics`` array into Odoo counter fields.

    Returns a dictionary with ``like_count``, ``comment_count``, ``share_count``,
    ``click_count``, ``impression_count``, ``buffer_follows_count``, and
    ``engagement``.
    """
    result = {
        "like_count": 0,
        "comment_count": 0,
        "share_count": 0,
        "click_count": 0,
        "impression_count": 0,
        "buffer_follows_count": 0,
        "engagement": 0.0,
    }
    explicit_engagement = None
    best_impressions = 0
    best_reach = 0

    for item in metrics_list or []:
        if not isinstance(item, dict):
            continue
        metric_type = (item.get("type") or item.get("name") or "").strip().lower()
        value = item.get("value")
        unit = (item.get("unit") or "").strip().lower()
        if value is None:
            continue
        try:
            num = float(value)
        except (TypeError, ValueError):
            continue

        if metric_type in ("reactions", "likes", "like", "favorites", "favourite"):
            result["like_count"] = max(result["like_count"], int(round(num)))
        elif metric_type in ("comments", "comment", "replies"):
            result["comment_count"] = max(result["comment_count"], int(round(num)))
        elif metric_type in ("shares", "share", "reposts", "retweets", "reblogs"):
            result["share_count"] = max(result["share_count"], int(round(num)))
        elif metric_type in ("clicks", "click", "link_clicks"):
            result["click_count"] = max(result["click_count"], int(round(num)))
        elif metric_type in ("impressions", "impression", "views", "plays"):
            best_impressions = max(best_impressions, int(round(num)))
        elif metric_type in ("reach",):
            best_reach = max(best_reach, int(round(num)))
        elif metric_type in ("follows", "new_follows", "followers_gained"):
            result["buffer_follows_count"] = max(
                result["buffer_follows_count"], int(round(num))
            )
        elif metric_type in ("engagement_rate", "engagementrate", "engagement"):
            if unit == "percentage" or num > 1:
                explicit_engagement = num / 100.0
            else:
                explicit_engagement = num

    result["impression_count"] = best_impressions or best_reach
    if explicit_engagement is not None:
        result["engagement"] = round(explicit_engagement, 4)
    elif result["impression_count"]:
        interactions = (
            result["like_count"]
            + result["comment_count"]
            + result["share_count"]
            + result["click_count"]
        )
        result["engagement"] = round(interactions / result["impression_count"], 4)
    return result


class BufferNotFoundError(UserError):
    """Raised when Buffer positively reports that a resource does not exist."""


class BufferUploadScopeError(UserError):
    """Raised when the upload service rejects a token lacking assets:write scope."""


class BufferClient:
    """HTTP client encapsulating Buffer's GraphQL endpoint and tus uploader."""

    def __init__(
        self,
        api_key,
        api_url=BUFFER_API_URL,
        upload_url=BUFFER_UPLOAD_URL,
        timeout=DEFAULT_TIMEOUT,
    ):
        if not api_key or not str(api_key).strip():
            raise SocialCredentialsError("Buffer API key is missing.")
        self.api_key = str(api_key).strip()
        self.api_url = api_url
        self.upload_url = upload_url
        self.timeout = timeout

    def _auth_headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def execute(self, query, variables=None):
        """Send a GraphQL query/mutation and return its ``data`` dictionary."""
        payload = {"query": query}
        if variables is not None:
            payload["variables"] = variables
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                headers=self._auth_headers(),
                timeout=self.timeout,
            )
        except requests.RequestException as error:
            raise UserError(f"Could not connect to Buffer API: {error}") from error

        if response.status_code in (401, 403):
            raise SocialCredentialsError(
                f"Buffer rejected the API key (HTTP {response.status_code})."
            )
        if response.status_code >= 400:
            raise UserError(
                f"Buffer API returned HTTP {response.status_code}: {response.text}"
            )

        try:
            body = response.json()
        except ValueError as error:
            raise UserError(
                f"Buffer API returned invalid JSON: {response.text[:300]}"
            ) from error

        errors = body.get("errors")
        if errors:
            messages = "; ".join(
                err.get("message", str(err)) for err in errors
            )
            lowered = messages.lower()
            if any(
                code in lowered
                for code in ("unauthorized", "unauthenticated", "invalid api key")
            ):
                raise SocialCredentialsError(f"Buffer authentication error: {messages}")
            if "not found" in lowered:
                raise BufferNotFoundError(f"Buffer resource not found: {messages}")
            raise UserError(f"Buffer GraphQL error: {messages}")

        return body.get("data") or {}

    def get_organizations(self):
        """Return the organizations accessible by the API key."""
        data = self.execute(QUERY_ORGANIZATIONS)
        account = data.get("account") or {}
        return account.get("organizations") or []

    def get_channels(self, organization_id):
        """Return the social channels belonging to ``organization_id``."""
        if not organization_id:
            return []
        data = self.execute(
            QUERY_CHANNELS,
            variables={"input": {"organizationId": organization_id}},
        )
        return data.get("channels") or []

    def list_all_channels(self):
        """Fetch organizations and return ``(organizations, channels_with_org)``."""
        organizations = self.get_organizations()
        all_channels = []
        for org in organizations:
            org_id = org.get("id")
            org_name = org.get("name") or org_id
            for channel in self.get_channels(org_id):
                entry = dict(channel)
                entry["organizationId"] = org_id
                entry["organizationName"] = org_name
                all_channels.append(entry)
        return organizations, all_channels

    def upload_asset(self, filename, organization_id, raw_bytes, mimetype=None):
        """Upload a media file via Buffer's single-request tus endpoint.

        Returns the Buffer ``AssetId`` string on success.
        """
        if not organization_id:
            raise UserError("Buffer organization ID is required to upload media.")
        if not raw_bytes:
            raise UserError(f"Media file '{filename}' is empty.")
        if len(raw_bytes) > MAX_SINGLE_UPLOAD_BYTES:
            raise UserError(
                f"Media file '{filename}' exceeds Buffer's 100 MB single-request upload limit."
            )

        encoded_filename = base64.b64encode(filename.encode("utf-8")).decode("ascii")
        encoded_org = base64.b64encode(str(organization_id).encode("utf-8")).decode(
            "ascii"
        )
        metadata_parts = [
            f"filename {encoded_filename}",
            f"organizationId {encoded_org}",
        ]
        if mimetype:
            encoded_type = base64.b64encode(mimetype.encode("utf-8")).decode("ascii")
            metadata_parts.append(f"filetype {encoded_type}")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Tus-Resumable": "1.0.0",
            "Content-Type": "application/offset+octet-stream",
            "Upload-Length": str(len(raw_bytes)),
            "Upload-Metadata": ",".join(metadata_parts),
        }
        try:
            response = requests.post(
                self.upload_url,
                data=raw_bytes,
                headers=headers,
                timeout=UPLOAD_TIMEOUT,
            )
        except requests.RequestException as error:
            raise UserError(
                f"Could not upload media '{filename}' to Buffer: {error}"
            ) from error

        if response.status_code in (401, 403):
            raise BufferUploadScopeError(
                f"Buffer upload service rejected the request (HTTP {response.status_code}): "
                f"{response.text[:300]}"
            )
        if response.status_code not in (200, 201):
            raise UserError(
                f"Buffer media upload failed (HTTP {response.status_code}): "
                f"{response.text[:300]}"
            )

        asset_id = self._extract_asset_id(response)
        if not asset_id:
            raise UserError(
                f"Buffer media upload for '{filename}' succeeded without returning an asset ID."
            )
        return asset_id

    @staticmethod
    def _extract_asset_id(response):
        """Extract the Buffer AssetId from the JSON body or ``Location`` header."""
        try:
            body = response.json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            if body.get("id"):
                return str(body["id"])
            if body.get("assetId"):
                return str(body["assetId"])
            nested = body.get("asset")
            if isinstance(nested, dict) and nested.get("id"):
                return str(nested["id"])
        location = response.headers.get("Location") or ""
        if location:
            path = urlparse(location).path.rstrip("/")
            if path:
                return path.rsplit("/", 1)[-1]
        return None

    def create_post(
        self,
        channel_id,
        text,
        scheduling_type="automatic",
        mode="shareNow",
        due_at=None,
        assets=None,
        metadata=None,
    ):
        """Create/schedule a post in Buffer and return the created ``post`` dict."""
        post_input = {
            "channelId": channel_id,
            "text": text or "",
            "schedulingType": scheduling_type,
            "mode": mode,
        }
        if due_at:
            post_input["dueAt"] = due_at
        if assets:
            post_input["assets"] = assets
        if metadata:
            post_input["metadata"] = metadata

        data = self.execute(MUTATION_CREATE_POST, variables={"input": post_input})
        result = data.get("createPost") or {}
        typename = result.get("__typename")
        if typename == "PostActionSuccess" or result.get("post"):
            return result.get("post") or {}
        message = result.get("message") or "Unknown Buffer error while creating post."
        if "unauthorized" in message.lower() or "api key" in message.lower():
            raise SocialCredentialsError(message)
        raise UserError(message)

    def get_post(self, post_id):
        """Return the Buffer ``post`` dict or ``None`` if Buffer reports it missing."""
        if not post_id:
            return None
        try:
            data = self.execute(QUERY_POST, variables={"input": {"id": post_id}})
        except BufferNotFoundError:
            return None
        return data.get("post")

    def get_channel_posts(
        self,
        organization_id,
        channel_id,
        since_dt=None,
        statuses=("sent", "scheduled"),
        include_metrics=True,
        page_size=50,
        max_pages=5,
    ):
        """Fetch recent posts for ``channel_id`` ordered newest first.

        Automatically falls back from ``QUERY_POSTS_WITH_METRICS`` to
        ``QUERY_POSTS_BASIC`` if the API key lacks ``insightsRead`` scope or
        Buffer rejects the ``metrics`` selection.
        """
        if not organization_id or not channel_id:
            return []
        use_metrics = bool(include_metrics)
        cursor = None
        collected = []
        cutoff = None
        if since_dt is not None:
            cutoff = (
                since_dt.astimezone(timezone.utc).replace(tzinfo=None)
                if since_dt.tzinfo is not None
                else since_dt
            )

        for _page in range(max_pages):
            variables = {
                "first": page_size,
                "after": cursor,
                "input": {
                    "organizationId": organization_id,
                    "filter": {
                        "channelIds": [channel_id],
                        "status": list(statuses),
                    },
                    "sort": [{"field": "dueAt", "direction": "desc"}],
                },
            }
            query = QUERY_POSTS_WITH_METRICS if use_metrics else QUERY_POSTS_BASIC
            try:
                data = self.execute(query, variables=variables)
            except (UserError, SocialCredentialsError) as error:
                if use_metrics and self._is_metrics_unavailable_error(error):
                    _logger.warning(
                        "Buffer metrics field unavailable for channel %s; "
                        "falling back to basic posts query: %s",
                        channel_id,
                        error,
                    )
                    use_metrics = False
                    data = self.execute(QUERY_POSTS_BASIC, variables=variables)
                else:
                    raise

            posts_conn = data.get("posts") or {}
            edges = posts_conn.get("edges") or []
            reached_cutoff = False
            for edge in edges:
                node = (edge or {}).get("node") or {}
                if not node.get("id"):
                    continue
                post_dt = parse_buffer_datetime(
                    node.get("sentAt") or node.get("dueAt")
                )
                if cutoff and post_dt and post_dt < cutoff:
                    reached_cutoff = True
                    continue
                collected.append(node)

            page_info = posts_conn.get("pageInfo") or {}
            if reached_cutoff or not page_info.get("hasNextPage"):
                break
            cursor = page_info.get("endCursor")
            if not cursor:
                break

        return collected

    @staticmethod
    def _is_metrics_unavailable_error(error):
        msg = str(error).lower()
        return any(
            token in msg
            for token in (
                "metrics",
                "insights",
                "scope",
                "cannot query field",
                "forbidden",
            )
        )

    def delete_post(self, post_id):
        """Delete a post in Buffer and return the deleted ID."""
        if not post_id:
            raise UserError("Buffer post ID is missing.")
        data = self.execute(
            MUTATION_DELETE_POST, variables={"input": {"id": post_id}}
        )
        result = data.get("deletePost") or {}
        typename = result.get("__typename")
        if typename == "DeletePostSuccess" or (
            result.get("id") and "error" not in (typename or "").lower()
        ):
            return result.get("id") or post_id
        message = result.get("message") or "Buffer refused to delete the post."
        if "not found" in message.lower():
            raise BufferNotFoundError(message)
        if "unauthorized" in message.lower() or "api key" in message.lower():
            raise SocialCredentialsError(message)
        raise UserError(message)
