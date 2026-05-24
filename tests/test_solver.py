from seat_planner.models import GraduateGroup, Table, VenueLayout
from seat_planner.solver import AssignmentResult, assign_groups_to_tables, assign_groups_with_cp, validate_assignment, calculate_friend_score


def test_assign_groups_to_tables_exact_fit():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=3),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=3), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    assert not result.unassigned_groups
    assert result.table_assignments["T1"][0].graduate_id == "G1"
    assert result.table_assignments["T2"][0].graduate_id == "G2"
    assert validate_assignment(result, venue)


def test_assign_groups_to_tables_when_over_capacity():
    groups = [GraduateGroup(graduate_id="G1", name="Alice", group_size=5)]
    tables = [Table(table_id="T1", capacity=4)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    assert len(result.unassigned_groups) == 1
    assert result.unassigned_groups[0].graduate_id == "G1"
    assert result.table_assignments == {}


def test_assign_groups_with_friends():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=2, nearby_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=2, nearby_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Charlie", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=4), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    assert not result.unassigned_groups
    # G1 and G2 should be at the same table (T1) since they are friends
    t1_groups = [g.graduate_id for g in result.table_assignments["T1"]]
    assert set(t1_groups) == {"G1", "G2"}
    assert result.table_assignments["T2"][0].graduate_id == "G3"
    assert calculate_friend_score(result) == 1  # One friend pair
    assert validate_assignment(result, venue)


def test_assign_groups_with_cp():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=2, nearby_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=2, nearby_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Charlie", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=4), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_with_cp(groups, venue)
    assert not result.unassigned_groups
    # Should assign G1 and G2 to T1, G3 to T2
    t1_groups = [g.graduate_id for g in result.table_assignments["T1"]]
    assert set(t1_groups) == {"G1", "G2"}
    assert result.table_assignments["T2"][0].graduate_id == "G3"
    assert calculate_friend_score(result) == 1
    assert validate_assignment(result, venue)


def test_assign_groups_with_cp_progress():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=2, nearby_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=2, nearby_ids=["G1"]),
    ]
    tables = [Table(table_id="T1", capacity=4)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_with_cp(groups, venue, progress=True)
    assert not result.unassigned_groups
    assert result.table_assignments["T1"][0].graduate_id == "G1"
    assert result.table_assignments["T1"][1].graduate_id == "G2"
    assert validate_assignment(result, venue)


def test_assign_groups_with_layout_adjacency():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=3, nearby_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=3, nearby_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Charlie", group_size=2),
    ]
    # Tables in 2x2 grid: T11(1,1), T12(1,2), T21(2,1), T22(2,2)
    tables = [
        Table(table_id="T11", capacity=3, row=1, col=1),
        Table(table_id="T12", capacity=3, row=1, col=2),
        Table(table_id="T21", capacity=2, row=2, col=1),
    ]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    assert not result.unassigned_groups
    # G1 and G2 are friends, but each needs 3 seats, T11 and T12 are adjacent
    # Should assign G1 to T11, G2 to T12 (adjacent), G3 to T21
    g1_table = next(table for table, gs in result.table_assignments.items() if any(g.graduate_id == "G1" for g in gs))
    g2_table = next(table for table, gs in result.table_assignments.items() if any(g.graduate_id == "G2" for g in gs))
    assert g2_table in venue.neighbors(g1_table) or g1_table == g2_table
    assert validate_assignment(result, venue)


def test_assign_groups_to_tables_with_must_sit_together():
    """Test greedy solver with must_sit_together constraints."""
    groups = [
        GraduateGroup(graduate_id="G1", name="Sibling A", group_size=2, must_sit_together_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Sibling B", group_size=1, must_sit_together_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Friend", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=5), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    # G1 and G2 must sit at same table (total 3 seats, fits in T1)
    assert not result.unassigned_groups
    assert result.invalid_constraints == []
    t1_groups = [g.graduate_id for g in result.table_assignments["T1"]]
    assert set(t1_groups) == {"G1", "G2"}
    assert validate_assignment(result, venue)


def test_assign_groups_to_tables_with_unsatisfiable_constraint():
    """Test that entire constraint group is unassigned when it can't fit."""
    groups = [
        GraduateGroup(graduate_id="G1", name="Sibling A", group_size=4, must_sit_together_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Sibling B", group_size=4, must_sit_together_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Friend", group_size=2),
    ]
    # G1 + G2 need 8 seats but largest table is 6
    tables = [Table(table_id="T1", capacity=6), Table(table_id="T2", capacity=4)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    # G1 and G2 can't fit together, so both are unassigned (atomic failure)
    assert len(result.unassigned_groups) == 2
    assert set(g.graduate_id for g in result.unassigned_groups) == {"G1", "G2"}
    assert result.invalid_constraints == ["G1;G2"]
    # G3 should be assigned
    assert result.table_assignments["T1"][0].graduate_id == "G3"
    assert validate_assignment(result, venue)


def test_assign_groups_to_tables_with_multiple_constraint_groups():
    """Test multiple independent constraint groups."""
    groups = [
        GraduateGroup(graduate_id="G1", name="Sibling A1", group_size=2, must_sit_together_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Sibling A2", group_size=2, must_sit_together_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Sibling B1", group_size=1, must_sit_together_ids=["G4"]),
        GraduateGroup(graduate_id="G4", name="Sibling B2", group_size=1, must_sit_together_ids=["G3"]),
    ]
    tables = [Table(table_id="T1", capacity=4), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_to_tables(groups, venue)
    assert not result.unassigned_groups
    assert result.invalid_constraints == []
    # Check constraints are satisfied
    assert validate_assignment(result, venue)


def test_assign_groups_with_cp_and_must_sit_together():
    """Test CP solver with must_sit_together constraints."""
    groups = [
        GraduateGroup(graduate_id="G1", name="Sibling A", group_size=2, must_sit_together_ids=["G2"]),
        GraduateGroup(graduate_id="G2", name="Sibling B", group_size=1, must_sit_together_ids=["G1"]),
        GraduateGroup(graduate_id="G3", name="Friend", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=5), Table(table_id="T2", capacity=2)]
    venue = VenueLayout.from_tables(tables)

    result = assign_groups_with_cp(groups, venue)
    # G1 and G2 must sit at same table
    assert not result.unassigned_groups
    t1_groups = [g.graduate_id for g in result.table_assignments.get("T1", [])]
    if t1_groups:
        # If T1 has any assignment, check if constraints are satisfied
        if "G1" in t1_groups:
            assert "G2" in t1_groups
    assert validate_assignment(result, venue)
