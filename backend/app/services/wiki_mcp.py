import json
import logging
import os
from typing import Any
from urllib.parse import urlparse, urlunparse

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.core.config import settings

logger = logging.getLogger(__name__)

class WikiMCPConnector:
    """XWiki connector implemented through the XWiki MCP server."""

    def _normalize_base_url(self, raw_url: str) -> str:
        url = (raw_url or "").strip().rstrip("/")
        if not url:
            return ""

        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return url

        path = parsed.path.rstrip("/")
        for marker in ("/bin/view", "/bin/wiki", "/view", "/wiki"):
            index = path.find(marker)
            if index != -1:
                path = path[:index]
                break

        return urlunparse((parsed.scheme, parsed.netloc, path.rstrip("/"), "", "", "")).rstrip("/")

    def _npx_command(self) -> str:
        return "npx.cmd" if os.name == "nt" else "npx"

    def _server_params(self) -> StdioServerParameters:
        env = os.environ.copy()
        base_url = self._normalize_base_url(settings.wiki_base_url)
        username = (settings.wiki_username or "").strip()
        password = (settings.wiki_api_token or "").strip()

        if base_url:
            env["XWIKI_BASE_URL"] = base_url
        if username:
            env["XWIKI_USERNAME"] = username
        if password:
            env["XWIKI_TOKEN"] = password
        if username and password:
            env["XWIKI_AUTH_TYPE"] = "token"

        env["XWIKI_REST_PATH"] = "/xwiki/rest?authenticator=token&"
        env["XWIKI_WIKI_NAME"] = "xwiki"

        logger.info(f"ENV values {env}")

        return StdioServerParameters(
            command=self._npx_command(),
            args=["xwiki-mcp"],
            env=env,
        )

    def _preview_text(self, value: Any, limit: int = 500) -> str:
        text = str(value or "")
        return text if len(text) <= limit else f"{text[:limit]}..."

    def _tool_response_summary(self, tool_response: Any) -> dict[str, Any]:
        content = getattr(tool_response, "content", None)
        content_types: list[str] = []
        if isinstance(content, list):
            for item in content:
                if isinstance(item, dict):
                    content_types.append(str(item.get("type") or item.get("mimeType") or type(item).__name__))
                else:
                    content_types.append(type(item).__name__)

        structured = self._structured_content(tool_response)
        structured_type = type(structured).__name__ if structured is not None else None

        return {
            "response_type": type(tool_response).__name__,
            "content_blocks": len(content) if isinstance(content, list) else 0,
            "content_types": content_types,
            "structured_content_type": structured_type,
            "text_preview": self._preview_text(self._response_text(tool_response)),
        }

    def _extract_items(self, payload: Any) -> list[dict[str, Any]]:
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]

        if not isinstance(payload, dict):
            return []

        for key in ("items", "results", "searchResults", "pages", "documents", "entries", "data", "matches"):
            value = payload.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]

        response = payload.get("response")
        if isinstance(response, dict):
            docs = response.get("docs")
            if isinstance(docs, list):
                return [item for item in docs if isinstance(item, dict)]

        if any(key in payload for key in ("title", "name", "text", "summary", "content", "url", "link")):
            return [payload]

        return []

    def _text_content_blocks(self, tool_response: Any) -> list[str]:
        content = getattr(tool_response, "content", None)
        if not isinstance(content, list):
            return []

        blocks: list[str] = []
        for item in content:
            text = item.get("text") if isinstance(item, dict) else getattr(item, "text", None)
            if isinstance(text, str) and text.strip():
                blocks.append(text.strip())
        return blocks

    def _structured_content(self, tool_response: Any) -> Any:
        if isinstance(tool_response, dict):
            return tool_response.get("structuredContent") or tool_response.get("structured_content")

        return getattr(tool_response, "structuredContent", None) or getattr(tool_response, "structured_content", None)

    def _extract_response_items(self, tool_response: Any) -> list[dict[str, Any]]:
        items = self._extract_items(self._structured_content(tool_response))
        if items:
            logger.info("Wiki MCP structured content parsed | item_count=%s", len(items))
            return items

        for block in self._text_content_blocks(tool_response):
            try:
                parsed = json.loads(block)
            except json.JSONDecodeError:
                logger.debug("Wiki MCP text block was not valid JSON | preview=%s", self._preview_text(block))
                continue

            items = self._extract_items(parsed)
            if items:
                logger.info("Wiki MCP text content parsed into items | item_count=%s", len(items))
                return items

        logger.info("Wiki MCP response did not contain structured items")
        return []

    def _response_text(self, tool_response: Any) -> str:
        return "\n\n".join(self._text_content_blocks(tool_response)).strip()

    def _item_matches_department(self, item: dict, department: str) -> bool:
        dept = (department or "").strip().lower()
        if not dept:
            return True

        searchable_parts = [
            item.get("space"),
            item.get("spaces"),
            item.get("title"),
            item.get("name"),
            item.get("fullName"),
            item.get("reference"),
            item.get("url"),
            item.get("link"),
            item.get("section"),
        ]
        haystack = " ".join(str(part) for part in searchable_parts if part).lower()
        return dept in haystack

    def _build_page_url(self, base_url: str, item: dict[str, Any]) -> str:
        explicit_url = item.get("section") or item.get("url") or item.get("link") or item.get("xwikiAbsoluteUrl")
        if explicit_url:
            return str(explicit_url)

        full_name = item.get("fullName") or item.get("reference") or item.get("id")
        if isinstance(full_name, str) and full_name:
            normalized = full_name.replace(" ", "").replace(".", "/")
            return f"{base_url}/bin/view/{normalized}"

        title = item.get("title") or item.get("name") or "Wiki Page"
        return f"{base_url}/bin/view/{title}"

    def _score(self, item: dict[str, Any]) -> float:
        raw_score = item.get("score", item.get("relevance", item.get("rank", 0.5)))
        try:
            return float(raw_score)
        except (TypeError, ValueError):
            return 0.5

    def _map_item(self, base_url: str, item: dict[str, Any]) -> dict:
        title = item.get("title") or item.get("name") or item.get("fullName") or "Wiki Page"
        summary = (
            item.get("text")
            or item.get("summary")
            or item.get("excerpt")
            or item.get("description")
            or item.get("content")
            or item.get("title")
            or ""
        )
        updated_at = item.get("updated_at") or item.get("modified") or item.get("date") or "latest"

        return {
            "text": str(summary),
            "score": self._score(item),
            "source_type": "Wiki",
            "source_label": f"🌐 Wiki MCP ({title}, {updated_at})",
            "file_name": str(title),
            "section": self._build_page_url(base_url, item),
        }

    def _fallback_result(self, department: str, query: str, response_text: str) -> dict:
        label = department or "Wiki Context"
        return {
            "text": response_text,
            "score": 0.5,
            "source_type": "Wiki",
            "source_label": f"🌐 Wiki MCP ({label})",
            "file_name": label,
            "section": query,
        }

    async def search(self, department: str, query: str, top_k: int = 5) -> list[dict]:
        base_url = self._normalize_base_url(settings.wiki_base_url)
        if not base_url:
            logger.warning("Wiki MCP search skipped because wiki_base_url is empty")
            return []

        logger.info(
            "Wiki MCP search started | department=%s | query=%s | top_k=%s | base_url=%s | username_present=%s | token_present=%s",
            department,
            query,
            top_k,
            base_url,
            bool((settings.wiki_username or "").strip()),
            bool((settings.wiki_api_token or "").strip()),
        )

        try:
            logger.info("Wiki MCP launching stdio server | command=%s | args=%s", self._npx_command(), ["xwiki-mcp"])
            async with stdio_client(self._server_params()) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    logger.info("Wiki MCP session created, initializing")
                    await session.initialize()
                    logger.info("Wiki MCP session initialized, calling search tool")
                    tool_response = await session.call_tool(
                        name="search",
                        arguments={"query": query, "engine": "legacy"},
                    )
                    logger.info("Wiki MCP tool call was completed | summary=%s", self._tool_response_summary(tool_response))
        except Exception:
            logger.exception("Wiki MCP search failed | department=%s | query=%s", department, query)
            return []

        items = self._extract_response_items(tool_response)
        if items:
            filtered_items = [item for item in items if self._item_matches_department(item, department)] or items
            logger.info(
                "Wiki MCP items extracted | raw_count=%s | filtered_count=%s | department=%s",
                len(items),
                len(filtered_items),
                department,
            )
            return [self._map_item(base_url, item) for item in filtered_items[:top_k]]

        response_text = self._response_text(tool_response)
        if response_text:
            logger.info("Wiki MCP returned text-only response | preview=%s", self._preview_text(response_text))
            return [self._fallback_result(department, query, response_text)]

        logger.warning("Wiki MCP returned no usable content | department=%s | query=%s", department, query)
        return []
