from app.services.fusion import FusionService

def test_fusion_deduplicates():
    rows = [{"text":"abc", "score":0.9}, {"text":"abc", "score":0.8}, {"text":"xyz", "score":0.7}]
    assert len(FusionService().fuse(rows)) == 2
