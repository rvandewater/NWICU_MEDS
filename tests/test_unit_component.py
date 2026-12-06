"""NWICU codes that end in a unit, tested with suMEDS's shared `UnitComponentContract`.

The contract finds every code of the spec whose last component is a unit and evaluates it with
dftly, as MEDS-Extract does: the component is the unit stripped, `UNK` where a row records none
or a blank one, and the `unit` metadata stays the raw column. `expected_unit_events` pins the
events it finds, so a new code that ends in a unit is a conscious change here.
"""

from sumeds.testing.contracts import UnitComponentContract


class TestUnitComponents(UnitComponentContract):
    spec = "NWICU"
    expected_unit_events = (
        "data/nw_hosp/labevents/lab_result",
        "data/nw_hosp/prescriptions/prescription_start",
        "data/nw_icu/chartevents/event",
    )
    require_unit_in_code = True
