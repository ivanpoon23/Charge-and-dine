from stations import max_power_kw

STATION = {
    "ev_charging_units": [
        {"connectors": {"J1772COMBO": {"power_kw": 350}}},
        {"connectors": {"TESLA": {"power_kw": 150}}},
        {"connectors": {"TESLA": {"power_kw": None}}},
    ]
}


def test_ignores_plugs_the_car_cannot_use():
    assert max_power_kw(STATION, {"TESLA"}) == 150
    
def test_adapter_unlocks_faster_plug():
    assert max_power_kw(STATION, {"TESLA", "J1772COMBO"}) == 350


def test_no_usable_plug_returns_zero():
    assert max_power_kw(STATION, {"CHADEMO"}) == 0