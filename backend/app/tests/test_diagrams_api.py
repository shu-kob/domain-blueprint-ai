def test_get_diagram_returns_nodes_and_edges(client, seeded):
    res = client.get("/api/uml/diagrams/dia_class")
    assert res.status_code == 200
    body = res.json()
    assert body["diagram_type"] == "class"
    names = {n["node_name"] for n in body["nodes"]}
    assert {"Order", "OrderLine", "Money", "Email", "Customer"}.issubset(names)
    assert len(body["edges"]) >= 4


def test_apply_operations_add_and_delete(client, seeded):
    res = client.post(
        "/api/uml/diagrams/dia_class/operations",
        json={
            "operations": [
                {
                    "op": "add_node",
                    "node": {
                        "node_id": "cls_payment",
                        "node_type": "entity",
                        "node_name": "Payment",
                        "properties": {"attributes": [], "methods": []},
                        "x": 200,
                        "y": 200,
                    },
                },
                {
                    "op": "add_edge",
                    "edge": {
                        "edge_id": "ce_payment",
                        "source_node_id": "cls_order",
                        "target_node_id": "cls_payment",
                        "relation_type": "association",
                        "label": "payment",
                    },
                },
            ]
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["applied"] == 2
    names = {n["node_name"] for n in body["diagram"]["nodes"]}
    assert "Payment" in names

    # Delete the new node and verify its edge is also gone
    res = client.post(
        "/api/uml/diagrams/dia_class/operations",
        json={"operations": [{"op": "delete_node", "node_id": "cls_payment"}]},
    )
    assert res.status_code == 200
    edges = res.json()["diagram"]["edges"]
    assert not any(e["edge_id"] == "ce_payment" for e in edges)


def test_move_node_persists_position(client, seeded):
    res = client.put(
        "/api/uml/diagrams/dia_class/nodes/cls_order/position",
        json={"x": 999.0, "y": 111.0},
    )
    assert res.status_code == 200
    node = next(n for n in res.json()["nodes"] if n["node_id"] == "cls_order")
    assert node["x"] == 999.0
    assert node["y"] == 111.0
