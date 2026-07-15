import hashlib

class FusionService:
    def fuse(self, results: list[dict], limit: int = 8) -> list[dict]:
        seen, fused = set(), []
        for item in sorted(results, key=lambda x: x.get("score", 0), reverse=True):
            text = item.get("text", "")
            fingerprint = hashlib.sha1(text[:500].encode("utf-8", errors="ignore")).hexdigest()
            if fingerprint in seen or not text:
                continue
            seen.add(fingerprint)
            fused.append(item)
            if len(fused) >= limit:
                break
        return fused
