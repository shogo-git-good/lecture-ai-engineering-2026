"""第5回 宿題（実装）: 検索結果に前後ページを付ける処理のテスト。

app.retrieval.search を差し替えるので、APIキーも検索DBも使わない。
"""

import json

from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.test import TestModel

from app import tools
from app.agent import NEIGHBORS_INSTRUCTIONS, agent
from app.retrieval import load_pages, search_with_neighbors


def _hit(page_id):
    page = next(p for p in load_pages() if p["page_id"] == page_id)
    return {**page, "distance": 0.1}


def _fake_search(monkeypatch, page_ids):
    hits = [_hit(page_id) for page_id in page_ids]
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: hits)
    return hits


def test_adds_previous_and_next_page(monkeypatch):
    _fake_search(monkeypatch, ["lec02-main-p052"])
    found = search_with_neighbors("LoRA")
    assert [p["page_id"] for p in found["hits"]] == ["lec02-main-p052"]
    assert [(p["page_id"], p["offset"]) for p in found["neighbors"]] == [
        ("lec02-main-p051", -1), ("lec02-main-p053", 1)]
    assert all(p["neighbor_of"] == "lec02-main-p052" for p in found["neighbors"])
    assert found["neighbors"][0]["content"]  # 引用情報だけでなく本文も返す


def test_does_not_duplicate_pages(monkeypatch):
    # p.51とp.52が両方ヒットしたら、互いを neighbor として重ねて返さない
    _fake_search(monkeypatch, ["lec02-main-p052", "lec02-main-p051"])
    found = search_with_neighbors("LoRA")
    ids = [p["page_id"] for p in found["hits"] + found["neighbors"]]
    assert len(ids) == len(set(ids))
    assert {p["page_id"] for p in found["neighbors"]} == {"lec02-main-p050", "lec02-main-p053"}


def test_does_not_cross_documents(monkeypatch):
    first = next(p for p in load_pages() if p["document_id"] == "lec02-main")
    _fake_search(monkeypatch, [first["page_id"]])
    found = search_with_neighbors("第2回")
    assert found["neighbors"]
    assert all(p["document_id"] == "lec02-main" for p in found["neighbors"])
    assert all(p["offset"] == 1 for p in found["neighbors"])


def test_neighbors_mode_reaches_the_model(monkeypatch):
    _fake_search(monkeypatch, ["lec02-main-p052"])
    model = TestModel(call_tools=["search_materials_with_neighbors"])
    with agent.override(model=model, instructions=NEIGHBORS_INSTRUCTIONS,
                        tools=[tools.search_materials_with_neighbors]):
        result = agent.run_sync("LoRAとは？")
    offered = {t.name for t in model.last_model_request_parameters.function_tools}
    assert offered == {"search_materials_with_neighbors"}
    returns = [p for m in result.all_messages() for p in m.parts if isinstance(p, ToolReturnPart)]
    data = json.loads(returns[0].content)
    assert [p["page_id"] for p in data["neighbors"]] == ["lec02-main-p051", "lec02-main-p053"]
    assert "search_materials_with_neighbors" in NEIGHBORS_INSTRUCTIONS
