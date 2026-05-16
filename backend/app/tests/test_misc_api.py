def test_health(client, seeded):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_projects_lists_demo_shop(client, seeded):
    res = client.get("/api/projects")
    assert res.status_code == 200
    projects = res.json()
    ids = {p["project_id"] for p in projects}
    assert "demo-shop" in ids
    demo = next(p for p in projects if p["project_id"] == "demo-shop")
    types = {d["diagram_type"] for d in demo["diagrams"]}
    assert types == {"usecase", "class", "sequence"}


def test_search_finds_nodes(client, seeded):
    res = client.get("/api/search", params={"q": "order"})
    assert res.status_code == 200
    hits = res.json()["hits"]
    assert any(h["node_name"] == "Order" for h in hits)
    assert any(h["node_name"] == "OrderLine" for h in hits)
