from scanner.assess import assess_host_ports


def test_assess_known_port():
    res = assess_host_ports("192.0.2.1", [{"port": 22, "open": True, "banner": ""}])
    assert res["host"] == "192.0.2.1"
    assert len(res["issues"]) == 1
    assert res["issues"][0]["service"].startswith("SSH")


def test_assess_unknown_port():
    res = assess_host_ports("192.0.2.2", [{"port": 5555, "open": True, "banner": "test"}])
    assert len(res["issues"]) == 1
    assert res["issues"][0]["service"] == "tcp/5555"
