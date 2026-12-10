"""Unit tests for the distance function used to match jobs to technicians."""
import pytest

from app.services.matching_service import haversine_distance


def test_same_point_is_zero_km():
    assert haversine_distance(29.65, -82.32, 29.65, -82.32) == 0


def test_one_degree_of_latitude_is_about_111_km():
    # One degree of latitude is roughly 111 km anywhere on Earth.
    assert haversine_distance(0, 0, 1, 0) == pytest.approx(111.19, abs=0.1)


def test_distance_is_symmetric():
    a_to_b = haversine_distance(29.65, -82.32, 25.76, -80.19)
    b_to_a = haversine_distance(25.76, -80.19, 29.65, -82.32)
    assert a_to_b == pytest.approx(b_to_a)
