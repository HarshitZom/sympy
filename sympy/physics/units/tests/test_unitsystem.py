from sympy.physics.units import DimensionSystem, joule, second, ampere

from sympy.core.numbers import Rational
from sympy.core.singleton import S
from sympy.functions import exp, sin, cos, log
from sympy.physics.units.definitions import c, kg, m, s
from sympy.physics.units.definitions.dimension_definitions import length, time
from sympy.physics.units.quantities import Quantity
from sympy.physics.units.unitsystem import UnitSystem
from sympy.physics.units.util import convert_to


def test_definition():
    # want to test if the system can have several units of the same dimension
    dm = Quantity("dm")
    base = (m, s)
    # base_dim = (m.dimension, s.dimension)
    ms = UnitSystem(base, (c, dm), "MS", "MS system")
    ms.set_quantity_dimension(dm, length)
    ms.set_quantity_scale_factor(dm, Rational(1, 10))

    assert set(ms._base_units) == set(base)
    assert set(ms._units) == {m, s, c, dm}
    # assert ms._units == DimensionSystem._sort_dims(base + (velocity,))
    assert ms.name == "MS"
    assert ms.descr == "MS system"


def test_str_repr():
    assert str(UnitSystem((m, s), name="MS")) == "MS"
    assert str(UnitSystem((m, s))) == "UnitSystem((meter, second))"

    assert repr(UnitSystem((m, s))) == "<UnitSystem: (%s, %s)>" % (m, s)


def test_convert_to():
    A = Quantity("A")
    A.set_global_relative_scale_factor(S.One, ampere)

    Js = Quantity("Js")
    Js.set_global_relative_scale_factor(S.One, joule*second)

    mksa = UnitSystem((m, kg, s, A), (Js,))
    assert convert_to(Js, mksa._base_units) == m**2*kg*s**-1/1000


def test_extend():
    ms = UnitSystem((m, s), (c,))
    Js = Quantity("Js")
    Js.set_global_relative_scale_factor(1, joule*second)
    mks = ms.extend((kg,), (Js,))

    res = UnitSystem((m, s, kg), (c, Js))
    assert set(mks._base_units) == set(res._base_units)
    assert set(mks._units) == set(res._units)


def test_dim():
    dimsys = UnitSystem((m, kg, s), (c,))
    assert dimsys.dim == 3


def test_is_consistent():
    dimension_system = DimensionSystem([length, time])
    us = UnitSystem([m, s], dimension_system=dimension_system)
    assert us.is_consistent == True


def test_get_units_non_prefixed():
    from sympy.physics.units import volt, ohm
    unit_system = UnitSystem.get_unit_system("SI")
    units = unit_system.get_units_non_prefixed()
    for prefix in ["giga", "tera", "peta", "exa", "zetta", "yotta", "kilo", "hecto", "deca", "deci", "centi", "milli", "micro", "nano", "pico", "femto", "atto", "zepto", "yocto"]:
        for unit in units:
            assert isinstance(unit, Quantity), f"{unit} must be a Quantity, not {type(unit)}"
            assert not unit.is_prefixed, f"{unit} is marked as prefixed"
            assert not unit.is_physical_constant, f"{unit} is marked as physics constant"
            assert not unit.name.name.startswith(prefix), f"Unit {unit.name} has prefix {prefix}"
    assert volt in units
    assert ohm in units

def test_derived_units_must_exist_in_unit_system():
    for unit_system in UnitSystem._unit_systems.values():
        for preferred_unit in unit_system.derived_units.values():
            units = preferred_unit.atoms(Quantity)
            for unit in units:
                assert unit in unit_system._units, f"Unit {unit} is not in unit system {unit_system}"


def test_collect_factor_and_dimension_with_functions():
    """Test that _collect_factor_and_dimension correctly handles functions with dimensionless arguments."""
    from sympy.physics.units import ohm, farad
    from sympy.physics.units.systems.si import SI
    from sympy.physics.units.dimensions import Dimension

    # second / (ohm * farad) is dimensionless (time/RC = 1)
    expr = second / (ohm * farad)
    factor, dim = SI._collect_factor_and_dimension(expr)
    assert SI.get_dimension_system().is_dimensionless(dim)

    # Test exp() with dimensionless argument
    exp_expr = exp(expr)
    exp_factor, exp_dim = SI._collect_factor_and_dimension(exp_expr)
    assert SI.get_dimension_system().is_dimensionless(exp_dim)
    assert exp_dim == Dimension(1)

    # Test that exp() can be added to dimensionless numbers
    add_expr = 100 + exp(expr)
    add_factor, add_dim = SI._collect_factor_and_dimension(add_expr)
    assert SI.get_dimension_system().is_dimensionless(add_dim)

    # Test other transcendental functions
    sin_expr = sin(expr)
    sin_factor, sin_dim = SI._collect_factor_and_dimension(sin_expr)
    assert SI.get_dimension_system().is_dimensionless(sin_dim)

    cos_expr = cos(expr)
    cos_factor, cos_dim = SI._collect_factor_and_dimension(cos_expr)
    assert SI.get_dimension_system().is_dimensionless(cos_dim)

    log_expr = log(expr)
    log_factor, log_dim = SI._collect_factor_and_dimension(log_expr)
    assert SI.get_dimension_system().is_dimensionless(log_dim)

    # Test nested functions
    nested_expr = exp(sin(expr))
    nested_factor, nested_dim = SI._collect_factor_and_dimension(nested_expr)
    assert SI.get_dimension_system().is_dimensionless(nested_dim)

    # Test complex expression
    complex_expr = 100 + exp(expr) + sin(expr) * cos(expr)
    complex_factor, complex_dim = SI._collect_factor_and_dimension(complex_expr)
    assert SI.get_dimension_system().is_dimensionless(complex_dim)
