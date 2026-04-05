from seat_planner.models import GraduateGroup, Table
from seat_planner.solver import AssignmentResult, assign_groups_to_tables, validate_assignment


def test_assign_groups_to_tables_exact_fit():
    groups = [
        GraduateGroup(graduate_id="G1", name="Alice", group_size=3),
        GraduateGroup(graduate_id="G2", name="Bob", group_size=2),
    ]
    tables = [Table(table_id="T1", capacity=3), Table(table_id="T2", capacity=2)]

    result = assign_groups_to_tables(groups, tables)
    assert not result.unassigned_groups
    assert result.table_assignments["T1"][0].graduate_id == "G1"
    assert result.table_assignments["T2"][0].graduate_id == "G2"
    assert validate_assignment(result, tables)


def test_assign_groups_to_tables_when_over_capacity():
    groups = [GraduateGroup(graduate_id="G1", name="Alice", group_size=5)]
    tables = [Table(table_id="T1", capacity=4)]

    result = assign_groups_to_tables(groups, tables)
    assert len(result.unassigned_groups) == 1
    assert result.unassigned_groups[0].graduate_id == "G1"
    assert result.table_assignments == {}
