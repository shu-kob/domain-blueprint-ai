from app.models import UmlDiagram, UmlEdge, UmlNode
from app.static_analysis import analyze_project


def _make_class_diagram(db, nodes, edges):
    db.add(
        UmlDiagram(
            diagram_id="d_test",
            project_id="p_test",
            diagram_name="t",
            diagram_type="class",
        )
    )
    for n in nodes:
        db.add(UmlNode(diagram_id="d_test", **n))
    for e in edges:
        db.add(UmlEdge(diagram_id="d_test", **e))
    db.commit()


def test_clean_project_passes(db_session, seeded):
    report = analyze_project(db_session, seeded)
    # The seeded project is intentionally clean
    assert report.ok, [i.message for i in report.issues]


def test_cycle_is_detected(db_session):
    _make_class_diagram(
        db_session,
        nodes=[
            {"node_id": "a", "node_type": "entity", "node_name": "A", "x": 0, "y": 0, "properties": {}},
            {"node_id": "b", "node_type": "entity", "node_name": "B", "x": 0, "y": 0, "properties": {}},
            {"node_id": "c", "node_type": "entity", "node_name": "C", "x": 0, "y": 0, "properties": {}},
        ],
        edges=[
            {"edge_id": "e1", "source_node_id": "a", "target_node_id": "b", "relation_type": "dependency"},
            {"edge_id": "e2", "source_node_id": "b", "target_node_id": "c", "relation_type": "dependency"},
            {"edge_id": "e3", "source_node_id": "c", "target_node_id": "a", "relation_type": "dependency"},
        ],
    )
    report = analyze_project(db_session, "p_test")
    assert not report.ok
    assert any(i.code == "CYCLE_DETECTED" for i in report.issues)


def test_ddd_boundary_violation(db_session):
    # OrderLine is owned by Order aggregate; ExternalThing must not reference it directly.
    _make_class_diagram(
        db_session,
        nodes=[
            {"node_id": "order", "node_type": "aggregate_root", "node_name": "Order", "x": 0, "y": 0, "properties": {}},
            {"node_id": "line", "node_type": "entity", "node_name": "OrderLine", "x": 0, "y": 0, "properties": {}},
            {"node_id": "other", "node_type": "entity", "node_name": "ExternalThing", "x": 0, "y": 0, "properties": {}},
        ],
        edges=[
            {"edge_id": "own", "source_node_id": "order", "target_node_id": "line", "relation_type": "association"},
            {"edge_id": "bad", "source_node_id": "other", "target_node_id": "line", "relation_type": "association"},
        ],
    )
    report = analyze_project(db_session, "p_test")
    codes = {i.code for i in report.issues}
    assert "DDD_BOUNDARY_VIOLATION" in codes


def test_sequence_message_missing_method_is_flagged(db_session):
    # Class diagram declares Order without a `cancel` method, sequence calls it.
    db_session.add(
        UmlDiagram(diagram_id="d_cls", project_id="p_test", diagram_name="c", diagram_type="class")
    )
    db_session.add(
        UmlNode(
            diagram_id="d_cls",
            node_id="order",
            node_type="aggregate_root",
            node_name="Order",
            properties={"methods": [{"name": "place"}]},
            x=0,
            y=0,
        )
    )
    db_session.add(
        UmlDiagram(diagram_id="d_seq", project_id="p_test", diagram_name="s", diagram_type="sequence")
    )
    db_session.add_all(
        [
            UmlNode(
                diagram_id="d_seq",
                node_id="ll_actor",
                node_type="lifeline",
                node_name=":Actor",
                properties={},
                x=0,
                y=0,
            ),
            UmlNode(
                diagram_id="d_seq",
                node_id="ll_order",
                node_type="lifeline",
                node_name=":Order",
                properties={"class_name": "Order"},
                x=0,
                y=0,
            ),
        ]
    )
    db_session.add(
        UmlEdge(
            diagram_id="d_seq",
            edge_id="m1",
            source_node_id="ll_actor",
            target_node_id="ll_order",
            relation_type="message_sync",
            label="cancel",
        )
    )
    db_session.commit()

    report = analyze_project(db_session, "p_test")
    assert any(i.code == "MESSAGE_METHOD_MISSING" for i in report.issues)
